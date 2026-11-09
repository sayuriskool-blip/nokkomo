"""Cloudinary posting queue for the Noki workflow: Reels posted on set days by a Make.com scenario.

  python queue_cloudinary.py check                    -> tests the Cloudinary credentials
  python queue_cloudinary.py upload RUN [--extra] [--date YYYY-MM-DD] [--dry-run]
        -> queues the run's video + caption for the next free weekly-minimum day (config schedule.minimum_days,
           Mon/Tue/Wed), or with --extra the next free other day (schedule.extra_days), or an exact --date
  python queue_cloudinary.py list                     -> what's queued (by date) and what's been posted
  python queue_cloudinary.py sync                     -> marks runs Make has posted as `posted`, with their link

RUN is a folder name in workflow/runs/ (or its path). Setup and the Make scenario: workflow/SETUP-make.md.

Credentials: CLOUDINARY_URL (cloudinary://<api_key>:<api_secret>@<cloud_name>) from the environment, or a line
`CLOUDINARY_URL=...` in %USERPROFILE%\\.nokkomo\\cloudinary.env (outside the repo; never commit it).

How the queue looks in Cloudinary (the Make scenario relies on this):
  - each video: resource_type video, public_id `noki/<run id>`, tags `noki-queue`, `queued`, `post-<YYYY-MM-DD>`
  - context `caption` = the Instagram caption (`@nokkomomints ` + the run's post_caption), `run` = the run id,
    `post_date` = the day it goes up (one video per day)
  - every day at schedule.daily_time (10:00) Make lists tag `post-<today>`; if a video has it, Make posts the Reel,
    reads its permalink, and sets tags `noki-queue,posted` and context `run|post_date|permalink|caption` (the date
    tag goes away, so a second run that day finds nothing). A failed day keeps its tags: `list` flags it as
    overdue; re-date it (delete it in Cloudinary, upload again with --date) or post it live.
  - `sync` (run by Claude) reads the `posted` ones back into their runs (mark_posted.sh with the permalink).
Standard library only (Python 3.9+).
"""
import base64, datetime, hashlib, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

WF = Path(__file__).resolve().parents[1]
ROOT = WF.parent
RUNS = WF / "runs"
QUEUE_TAG, QUEUED, POSTED = "noki-queue", "queued", "posted"
MAX_BYTES = 100 * 1024 * 1024          # Cloudinary free plan: videos up to 100 MB
CAPTION_MAX, HASHTAGS_MAX = 2200, 30   # Instagram limits
MENTION = "@nokkomomints"


# ------------------------------------------------------------------ credentials + HTTP
def creds():
    url = os.environ.get("CLOUDINARY_URL", "").strip()
    if not url:
        f = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".nokkomo" / "cloudinary.env"
        if f.is_file():
            for line in f.read_text(encoding="utf-8-sig").splitlines():
                if line.strip().startswith("CLOUDINARY_URL="):
                    url = line.split("=", 1)[1].strip().strip('"').strip("'")
    m = re.fullmatch(r"cloudinary://([^:]+):([^@]+)@([\w-]+)", url)
    if not m:
        sys.exit("No Cloudinary credentials. Put the line CLOUDINARY_URL=cloudinary://<key>:<secret>@<cloud> "
                 "(Cloudinary console -> Dashboard -> 'API environment variable') in "
                 "%USERPROFILE%\\.nokkomo\\cloudinary.env. See workflow/SETUP-make.md.")
    return {"key": m.group(1), "secret": m.group(2), "cloud": m.group(3)}


def request(method, url, c, body=None, headers=None, auth=True, timeout=600):
    req = urllib.request.Request(url, data=body, method=method, headers=dict(headers or {}))
    if auth:
        token = base64.b64encode(f"{c['key']}:{c['secret']}".encode()).decode()
        req.add_header("Authorization", f"Basic {token}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        sys.exit(f"Cloudinary {method} {url.split('?')[0]} failed: HTTP {e.code} {detail}")
    except urllib.error.URLError as e:
        sys.exit(f"Cloudinary unreachable: {e.reason}")


def api(c, path):
    return f"https://api.cloudinary.com/v1_1/{c['cloud']}/{path}"


def sign(params, secret):
    """Cloudinary upload signature: sorted k=v pairs joined by &, plus the secret, SHA-1."""
    to_sign = "&".join(f"{k}={params[k]}" for k in sorted(params) if params[k] not in (None, ""))
    return hashlib.sha1((to_sign + secret).encode("utf-8")).hexdigest()


def multipart(fields, file_field, file_name, data, content_type="video/mp4"):
    boundary = uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
    out.append((f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{file_name}"\r\n'
                f"Content-Type: {content_type}\r\n\r\n").encode("utf-8"))
    out.append(data)
    out.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    return b"".join(out), f"multipart/form-data; boundary={boundary}"


def by_tag(c, tag):
    """Videos with this tag, oldest upload first, with context (the same call Make's scenario makes)."""
    out, cursor = [], None
    while True:
        qs = "context=true&tags=true&direction=asc&max_results=500" + (f"&next_cursor={cursor}" if cursor else "")
        r = request("GET", api(c, f"resources/video/tags/{tag}") + "?" + qs, c)
        out += r.get("resources", [])
        cursor = r.get("next_cursor")
        if not cursor:
            return [x for x in out if QUEUE_TAG in (x.get("tags") or [])]


def ctx_escape(v):
    return str(v).replace("\\", "\\\\").replace("=", "\\=").replace("|", "\\|")


def search(c, expression, max_results=100):
    body = json.dumps({"expression": expression, "sort_by": [{"created_at": "asc"}],
                       "max_results": max_results, "with_field": ["context", "tags"]}).encode()
    return request("POST", api(c, "resources/search"), c, body, {"Content-Type": "application/json"}).get("resources", [])


def ctx(res):
    """Context comes back as {'custom': {...}} from some endpoints and flat from search."""
    cx = res.get("context") or {}
    return cx.get("custom", cx) if isinstance(cx, dict) else {}


# ------------------------------------------------------------------ runs
def run_dir(ref):
    p = Path(ref)
    if not p.is_absolute():
        p = RUNS / ref if not (Path.cwd() / ref).exists() else Path.cwd() / ref
    if not (p / "run.json").is_file():
        sys.exit(f"no run.json in {p}")
    return p


def load(p):
    return json.loads((p / "run.json").read_text(encoding="utf-8"))


def run_py(*args):
    subprocess.run([sys.executable, str(WF / "scripts" / "run.py"), *args], check=True)


def config():
    return json.loads((WF / "config.json").read_text(encoding="utf-8"))


def videos_dir():
    return ROOT / (config().get("delivery") or {}).get("videos_folder", "Noki videos")


def daily_time():
    t = (config().get("schedule") or {}).get("daily_time") or "18:30"
    h, m = (int(x) for x in t.split(":"))
    return datetime.time(h, m)


DAY_NAMES = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def slot_days(kind):
    """Weekdays (0=Mon) for a slot kind: 'min' = the weekly minimum, 'extra' = the other days."""
    s = config().get("schedule") or {}
    names = (s.get("minimum_days") if kind == "min" else s.get("extra_days")) or (
        ["mon", "tue", "wed"] if kind == "min" else ["thu", "fri", "sat", "sun"])
    return {DAY_NAMES.index(n.lower()[:3]) for n in names}


def next_post_date(queued, kind="min"):
    """The first free day of that kind, today included until 20 minutes before the posting time."""
    now = datetime.datetime.now()
    cutoff = datetime.datetime.combine(now.date(), daily_time()) - datetime.timedelta(minutes=20)
    day = now.date() if now < cutoff else now.date() + datetime.timedelta(days=1)
    taken = {ctx(r).get("post_date") for r in queued}
    days = slot_days(kind)
    while day.weekday() not in days or day.isoformat() in taken:
        day += datetime.timedelta(days=1)
    return day.isoformat()


def find_video(run):
    folder = (run.get("delivered") or {}).get("folder_name")
    if folder:
        f = videos_dir() / "Not posted yet" / f"{folder}.mp4"
        if f.is_file():
            return f
    if run.get("video") and (ROOT / run["video"]).is_file():
        return ROOT / run["video"]
    sys.exit(f"no video file for {run['id']}: expected 'Noki videos/Not posted yet/{folder}.mp4' or run.json 'video'")


def is_faststart(path):
    """Instagram's API wants the moov atom before mdat ("fast start")."""
    import struct
    order = []
    with open(path, "rb") as fh:
        while True:
            h = fh.read(8)
            if len(h) < 8:
                break
            size, typ = struct.unpack(">I4s", h)
            if size == 1:
                size = struct.unpack(">Q", fh.read(8))[0]
                fh.seek(size - 16, 1)
            elif size == 0:
                order.append(typ)
                break
            else:
                fh.seek(size - 8, 1)
            order.append(typ)
    return b"moov" in order and b"mdat" in order and order.index(b"moov") < order.index(b"mdat")


def build_caption(run):
    tags = (run.get("post_caption") or "").strip()
    if not tags:
        sys.exit(f"{run['id']} has no post_caption yet: write its hashtags first (noki-publish, 'Caption = hashtags').")
    caption = tags if tags.startswith(MENTION) else f"{MENTION} {tags}"
    if len(caption) > CAPTION_MAX:
        sys.exit(f"caption is {len(caption)} characters; Instagram allows {CAPTION_MAX}")
    if len(re.findall(r"(?<![\w#])#\w+", caption)) > HASHTAGS_MAX:
        sys.exit(f"caption has more than {HASHTAGS_MAX} hashtags")
    return caption


# ------------------------------------------------------------------ commands
def cmd_check():
    c = creds()
    r = request("GET", api(c, "ping"), c)
    print(f"Cloudinary OK (cloud '{c['cloud']}'): {r.get('status', r)}")
    q = search(c, f"tags={QUEUE_TAG} AND tags={QUEUED}")
    print(f"{len(q)} video(s) queued")


def cmd_upload(ref, dry_run=False, kind="min", date=None):
    p = run_dir(ref)
    run = load(p)
    if run.get("status") in ("posted", "queued", "scheduled"):
        sys.exit(f"{run['id']} is already {run['status']}; not queueing it again")
    if run.get("status") not in ("checked", "awaiting-approval", "rendered"):
        print(f"warning: {run['id']} has status '{run.get('status')}' (normally 'checked' before posting)", file=sys.stderr)
    video = find_video(run)
    size = video.stat().st_size
    if size > MAX_BYTES:
        sys.exit(f"{video.name} is {size / 1048576:.1f} MB; Cloudinary's free plan takes videos up to 100 MB")
    if not is_faststart(video):
        sys.exit(f"{video.name} isn't fast-start (Instagram's API needs it). Fix it with: ffmpeg -i in.mp4 -c copy "
                 f"-movflags +faststart out.mp4, then replace the file and run upload again.")
    caption = build_caption(run)
    c = None if dry_run else creds()
    queued = search(c, f"tags={QUEUE_TAG} AND tags={QUEUED}") if c else []
    if date:
        datetime.date.fromisoformat(date)
        if date in {ctx(r).get("post_date") for r in queued}:
            sys.exit(f"{date} already has a queued video; pick another --date")
        post_date = date
    else:
        post_date = next_post_date(queued, kind)
    params = {
        "public_id": f"noki/{run['id']}",
        "tags": f"{QUEUE_TAG},{QUEUED},post-{post_date}",
        "context": f"caption={ctx_escape(caption)}|run={ctx_escape(run['id'])}|post_date={post_date}",
        "overwrite": "false",
        "timestamp": str(int(time.time())),
    }
    if dry_run:
        print(json.dumps({"video": str(video), "size_mb": round(size / 1048576, 1), **params}, indent=2, ensure_ascii=False))
        return
    existing = search(c, f'public_id="noki/{run["id"]}"', 1)
    if existing:
        sys.exit(f"noki/{run['id']} is already in Cloudinary (tags {existing[0].get('tags')}); not uploading twice")
    fields = dict(params, api_key=c["key"], signature=sign(params, c["secret"]))
    body, ctype = multipart(fields, "file", video.name, video.read_bytes())
    print(f"uploading {video.name} ({size / 1048576:.1f} MB) ...")
    r = request("POST", api(c, "video/upload"), c, body, {"Content-Type": ctype}, auth=False)
    url = r.get("secure_url")
    if not url:
        sys.exit(f"upload returned no URL: {json.dumps(r)[:300]}")
    queue = {"service": "cloudinary", "public_id": r.get("public_id"), "url": url, "caption": caption,
             "post_date": post_date, "queued_at": r.get("created_at")}
    run_py("set", str(p), "queue", json.dumps(queue, ensure_ascii=False))
    run_py("status", str(p), "queued", f"in the Cloudinary queue; Make posts it on {post_date} at {daily_time():%H:%M}")
    print(f"queued for {post_date} at {daily_time():%H:%M}: {url}")


def cmd_list():
    c = creds()
    today = datetime.date.today().isoformat()
    q = sorted(by_tag(c, QUEUED), key=lambda r: ctx(r).get("post_date", ""))
    print(f"Queued (Make posts each one on its day at {daily_time():%H:%M}):" if q else "Queue is empty.")
    mins = slot_days("min")
    for res in q:
        cx = ctx(res)
        day = cx.get("post_date", "????-??-??")
        try:
            d = datetime.date.fromisoformat(day)
            label = f"{d:%a}" + (" (minimum)" if d.weekday() in mins else " (extra)")
        except ValueError:
            label = "?"
        late = "  <- OVERDUE: not posted on its day; re-date it" if day < today else ""
        print(f"  {day} {label:<14} {cx.get('run', res.get('public_id'))}  "
              f"({(res.get('bytes') or 0) / 1048576:.1f} MB){late}")
    done = by_tag(c, POSTED)
    if done:
        print("Posted by Make:")
        for res in done[-10:]:
            cx = ctx(res)
            print(f"  {cx.get('post_date', '?')}  {cx.get('run')}  {cx.get('permalink', '')}")


def cmd_sync():
    """Reads the Reels Make has confirmed (tag `posted`, context `permalink`) back into their runs."""
    c = creds()
    changed = 0
    for res in by_tag(c, POSTED):
        cx = ctx(res)
        rid, day, link = cx.get("run"), cx.get("post_date", ""), cx.get("permalink", "")
        p = RUNS / (rid or "")
        if not rid or not (p / "run.json").is_file():
            continue
        if load(p).get("status") == "posted":
            continue
        # mark_posted.sh sets status + post and removes the OneDrive copies once the Drive upload is verified
        bash = shutil.which("bash") or r"C:\Program Files\Git\bin\bash.exe"
        subprocess.run([bash, str(WF / "scripts" / "mark_posted.sh"), str(p), link], check=True)
        run_py("set", str(p), "post", json.dumps({"method": "make", "post_date": day, "permalink": link}))
        print(f"posted {day}: {rid} {link}")
        changed += 1
    print(f"{changed} run(s) marked posted. Add each link to its row in workflow/ideas/history.md.")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, rest = argv[0], argv[1:]
    if cmd == "check":
        cmd_check()
    elif cmd == "upload" and rest:
        date = rest[rest.index("--date") + 1] if "--date" in rest else None
        cmd_upload(rest[0], dry_run="--dry-run" in rest, kind="extra" if "--extra" in rest else "min", date=date)
    elif cmd == "list":
        cmd_list()
    elif cmd == "sync":
        cmd_sync()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
