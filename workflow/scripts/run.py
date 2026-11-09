"""Run tracker for the Noki video workflow. Every video gets one folder in workflow/runs/ with a run.json
holding its idea, status, project, render, brand check, revisions, delivery and Instagram result.

  python run.py new --mode auto|approval --title "Gym" --idea idea.json   -> prints the new run folder
  python run.py show RUN                 -> prints run.json
  python run.py set RUN key.path value   -> sets a field (value parsed as JSON if possible)
  python run.py status RUN STATUS [note] -> sets status and logs it
  python run.py log RUN "message"        -> appends to the run log
  python run.py list [--status S]        -> one line per run
  python run.py next-project             -> next free noki-shorts project name number (e.g. 10)

RUN may be a folder path or just the folder name inside workflow/runs/.
Statuses: idea, approved, building, rendered, checked, held, revising, awaiting-approval,
queued (waiting in the Cloudinary posting queue), scheduled (on Instagram's or a task's schedule), posted, failed
"""
import json, os, re, sys, datetime
from pathlib import Path

# run.json often holds emoji (captions); Windows consoles default to cp1252
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

WF = Path(__file__).resolve().parents[1]
RUNS = WF / "runs"
SHORTS = WF.parent / "videos" / "noki-shorts"
STATUSES = {"idea", "approved", "building", "rendered", "checked", "held", "revising", "awaiting-approval",
            "queued", "scheduled", "posted", "failed"}


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "video"


def run_dir(ref):
    p = Path(ref)
    if not p.is_absolute():
        p = RUNS / ref if not (Path.cwd() / ref).exists() else Path.cwd() / ref
    if not (p / "run.json").exists():
        sys.exit(f"no run.json in {p}")
    return p


def load(p):
    return json.loads((p / "run.json").read_text(encoding="utf-8"))


def save(p, data):
    data["updated"] = now()
    (p / "run.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def next_project_number():
    nums = [int(m.group(1)) for d in SHORTS.iterdir() if d.is_dir() and (m := re.match(r"(\d+)-", d.name))]
    return max(nums, default=0) + 1


def main(argv):
    if not argv:
        print(__doc__); return
    cmd, args = argv[0], argv[1:]
    if cmd == "new":
        mode = args[args.index("--mode") + 1] if "--mode" in args else "approval"
        title = args[args.index("--title") + 1] if "--title" in args else "untitled"
        idea = {}
        if "--idea" in args:
            idea = json.loads(Path(args[args.index("--idea") + 1]).read_text(encoding="utf-8"))
        RUNS.mkdir(parents=True, exist_ok=True)
        base = f"{datetime.date.today().isoformat()}-{slugify(title)}"
        p, i = RUNS / base, 2
        while p.exists():
            p, i = RUNS / f"{base}-{i}", i + 1
        p.mkdir()
        save(p, {"id": p.name, "created": now(), "mode": mode, "status": "idea", "title": title, "idea": idea,
                 "project": None, "video": None, "check": None, "revisions": [], "doc": None,
                 "delivered": {}, "post": None, "log": [{"at": now(), "msg": f"created ({mode} mode)"}]})
        print(p)
    elif cmd == "show":
        print(json.dumps(load(run_dir(args[0])), indent=2, ensure_ascii=False))
    elif cmd == "set":
        p = run_dir(args[0]); data = load(p)
        keys, raw = args[1].split("."), args[2]
        try:
            val = json.loads(raw)
        except json.JSONDecodeError:
            val = raw
        cur = data
        for k in keys[:-1]:
            cur = cur.setdefault(k, {})
        cur[keys[-1]] = val
        save(p, data)
    elif cmd == "status":
        p = run_dir(args[0]); data = load(p)
        if args[1] not in STATUSES:
            sys.exit(f"unknown status {args[1]}; use one of {sorted(STATUSES)}")
        data["status"] = args[1]
        data["log"].append({"at": now(), "msg": f"status -> {args[1]}" + (f": {args[2]}" if len(args) > 2 else "")})
        save(p, data)
    elif cmd == "log":
        p = run_dir(args[0]); data = load(p)
        data["log"].append({"at": now(), "msg": args[1]})
        save(p, data)
    elif cmd == "list":
        want = args[args.index("--status") + 1] if "--status" in args else None
        for d in sorted(RUNS.glob("*/run.json")):
            r = json.loads(d.read_text(encoding="utf-8"))
            if want and r["status"] != want:
                continue
            link = (r.get("post") or {}).get("permalink", "")
            print(f"{r['id']:<44} {r['mode']:<9} {r['status']:<18} {link}")
    elif cmd == "next-project":
        print(next_project_number())
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
