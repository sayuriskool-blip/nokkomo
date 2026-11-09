"""Cloudinary posting queue for the Noki workflow: one Reel a day, posted by a Make.com scenario.

  python queue_cloudinary.py check                    -> tests the Cloudinary credentials
  python queue_cloudinary.py upload RUN [--dry-run]   -> puts the run's video + caption at the end of the queue
  python queue_cloudinary.py list                     -> what's queued, in posting order (oldest upload first)
  python queue_cloudinary.py sync                     -> marks runs whose Reel Make has posted as `posted`

RUN is a folder name in workflow/runs/ (or its path). Setup and the Make scenario: workflow/SETUP-make.md.

Credentials: CLOUDINARY_URL (cloudinary://<api_key>:<api_secret>@<cloud_name>) from the environment, or a line
`CLOUDINARY_URL=...` in %USERPROFILE%\\.nokkomo\\cloudinary.env (outside the repo; never commit it).

How the queue looks in Cloudinary (the Make scenario relies on this):
  - each video: resource_type video, public_id `noki/<run id>`, tags `noki-queue` + `queued`
  - context `caption` = the Instagram caption (`@nokkomomints ` + the run's post_caption), `run` = the run id
  - Make posts the oldest `queued` one each day, then replaces its tags with `noki-queue,posted` and writes the
    Reel's link into context `permalink`; `sync` reads that back into the run.
Standard library only (Python 3.9+).
"""
import base64, hashlib, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.request, uuid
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


def multipart(fields, file_field, file_path):
    boundary = uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
    out.append((f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"\r\n'
                f"Content-Type: video/mp4\r\n\r\n").encode("utf-8"))
    out.append(file_path.read_bytes())
    out.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    return b"".join(out), f"multipart/form-data; boundary={boundary}"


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


def videos_dir():
    cfg = json.loads((WF / "config.json").read_text(encoding="utf-8"))
    return ROOT / (cfg.get("delivery") or {}).get("videos_folder", "Noki videos")


def find_video(run):
    folder = (run.get("delivered") or {}).get("folder_name")
    if folder:
        f = videos_dir() / "Not posted yet" / f"{folder}.mp4"
        if f.is_file():
            return f
    if run.get("video") and (ROOT / run["video"]).is_file():
        return ROOT / run["video"]
    sys.exit(f"no video file for {run['id']}: expected 'Noki videos/Not posted yet/{folder}.mp4' or run.json 'video'")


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


def cmd_upload(ref, dry_run=False):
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
    caption = build_caption(run)
    params = {
        "public_id": f"noki/{run['id']}",
        "tags": f"{QUEUE_TAG},{QUEUED}",
        "context": f"caption={ctx_escape(caption)}|run={ctx_escape(run['id'])}",
        "overwrite": "false",
        "timestamp": str(int(time.time())),
    }
    if dry_run:
        print(json.dumps({"video": str(video), "size_mb": round(size / 1048576, 1), **params}, indent=2, ensure_ascii=False))
        return
    c = creds()
    existing = search(c, f'public_id="noki/{run["id"]}"', 1)
    if existing:
        sys.exit(f"noki/{run['id']} is already in Cloudinary (tags {existing[0].get('tags')}); not uploading twice")
    fields = dict(params, api_key=c["key"], signature=sign(params, c["secret"]))
    body, ctype = multipart(fields, "file", video)
    print(f"uploading {video.name} ({size / 1048576:.1f} MB) ...")
    r = request("POST", api(c, "video/upload"), c, body, {"Content-Type": ctype}, auth=False)
    url = r.get("secure_url")
    if not url:
        sys.exit(f"upload returned no URL: {json.dumps(r)[:300]}")
    queue = {"service": "cloudinary", "public_id": r.get("public_id"), "url": url, "caption": caption,
             "queued_at": r.get("created_at")}
    run_py("set", str(p), "queue", json.dumps(queue, ensure_ascii=False))
    run_py("status", str(p), "queued", "in the Cloudinary queue; Make posts one Reel a day (workflow/SETUP-make.md)")
    print(f"queued: {url}")


def cmd_list():
    c = creds()
    q = search(c, f"tags={QUEUE_TAG} AND tags={QUEUED}")
    if not q:
        print("queue is empty")
    for i, res in enumerate(q, 1):
        cx = ctx(res)
        print(f"{i:>2}. {cx.get('run', res.get('public_id'))}  (uploaded {res.get('created_at', '?')[:10]}, "
              f"{(res.get('bytes') or 0) / 1048576:.1f} MB)")


def cmd_sync():
    c = creds()
    done = search(c, f"tags={QUEUE_TAG} AND tags={POSTED}")
    changed = 0
    for res in done:
        cx = ctx(res)
        rid, link = cx.get("run"), cx.get("permalink", "")
        if not rid or not (RUNS / rid / "run.json").is_file():
            continue
        p = RUNS / rid
        run = load(p)
        if run.get("status") == "posted":
            continue
        folder = (run.get("delivered") or {}).get("folder_name")
        src = videos_dir() / "Not posted yet" / f"{folder}.mp4" if folder else None
        if src and src.is_file():
            (videos_dir() / "Posted").mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(videos_dir() / "Posted" / src.name))
        run_py("set", str(p), "post", json.dumps({"method": "make", "permalink": link, "posted_from": res.get("secure_url")}))
        run_py("status", str(p), "posted", f"posted by Make from the Cloudinary queue{': ' + link if link else ''}")
        print(f"posted: {rid} {link}")
        changed += 1
    print(f"{changed} run(s) marked posted; update their rows in workflow/ideas/history.md")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, rest = argv[0], argv[1:]
    if cmd == "check":
        cmd_check()
    elif cmd == "upload" and rest:
        cmd_upload(rest[0], dry_run="--dry-run" in rest)
    elif cmd == "list":
        cmd_list()
    elif cmd == "sync":
        cmd_sync()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
