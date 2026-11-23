"""Local state, safe file access, media processing and native coding-agent jobs."""
from __future__ import annotations
import contextlib, datetime as dt, hashlib, html, json, mimetypes, os, re, shutil
import signal, sqlite3, subprocess, sys, threading, time, uuid
from pathlib import Path

APP = Path(__file__).resolve().parent
sys.path.insert(0,str(APP/'.tools'/'python'))
UTC = dt.timezone.utc
def now(): return dt.datetime.now(UTC).isoformat()
def uid(): return uuid.uuid4().hex[:16]
class AppError(Exception):
    def __init__(self, message, status=400): super().__init__(message); self.status = status
def read_json(path, default=None):
    try: return json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError): return {} if default is None else default
def write_json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.tmp'); temp.write_text(json.dumps(value, indent=2), encoding='utf-8'); temp.replace(path)
def child_env():
    env = os.environ.copy()
    for key in ('OPENAI_API_KEY','ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','CLAUDE_CODE_OAUTH_TOKEN'):
        env.pop(key, None)
    fallback=[]
    for scope,name in (('@ffmpeg-installer','ffmpeg'),('@ffprobe-installer','ffprobe')):
        for suffix in ('','.exe'):
            fallback.extend(str(p.parent) for p in (APP/'node_modules'/scope).glob('*/'+name+suffix) if p.is_file())
    env['PATH'] = os.pathsep.join([str(APP/'node_modules'/'.bin'), str(APP/'.tools'/'node_modules'/'.bin'), env.get('PATH',''), *fallback])
    cli=APP/'node_modules/hyperframes/dist/cli.js'
    if cli.is_file():env['NOKKOMO_HYPERFRAMES_CLI']=str(cli)
    env['PYTHONUNBUFFERED'] = '1'; env['NO_COLOR'] = '1'
    # Use the rendering tool's documented opt-out before starting any CLI.
    env['HYPERFRAMES_NO_TELEMETRY']='1';env['DO_NOT_TRACK']='1'
    return env
def tool(name):
    env = child_env(); found = shutil.which(name, path=env['PATH'])
    if not found and name in ('ffmpeg','ffprobe') and shutil.which('node'):
        package='@ffmpeg-installer/ffmpeg' if name=='ffmpeg' else '@ffprobe-installer/ffprobe'
        try:
            p=subprocess.run([shutil.which('node'),'-e',f'process.stdout.write(require({json.dumps(package)}).path)'],cwd=APP,capture_output=True,text=True,timeout=8)
            if p.returncode==0 and Path(p.stdout).is_file():return [p.stdout]
        except (OSError,subprocess.TimeoutExpired):pass
    if not found: return None
    # Windows .cmd cannot be started directly without a shell; resolve npm JS entrypoints.
    if os.name == 'nt' and found.lower().endswith(('.cmd','.bat')):
        candidates = {'npm':'npm/bin/npm-cli.js','hyperframes': 'hyperframes/dist/cli.js', 'claude': '@anthropic-ai/claude-code/cli.js', 'codex': '@openai/codex/bin/codex.js'}
        if name in candidates:
            for root in (Path(found).parent/'node_modules', Path(found).parent.parent, APP/'node_modules', APP/'.tools'/'node_modules'):
                js = root/candidates[name]
                if js.is_file(): return [shutil.which('node') or 'node', str(js)]
        return None
    return [found]
def command(name, *args):
    base = tool(name)
    if not base: raise AppError(f'{name} is not installed. Open Computer setup to install it.')
    return base + list(args)
def run_capture(args, cwd=None, timeout=30):
    try:
        p = subprocess.run(args, cwd=cwd, env=child_env(), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as e: raise AppError(str(e))
def redact(s):
    s = re.sub(r'cloudinary://[^\s\"\']+', 'cloudinary://[private]', str(s))
    return re.sub(r'\bsk-[A-Za-z0-9_-]{12,}', '[private key]', s)
def probe(path):
    code, out, err = run_capture(command('ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)), timeout=60)
    if code: raise AppError('This file could not be read as a video. ' + err[:200])
    data = json.loads(out); streams = data.get('streams',[])
    video = next((s for s in streams if s.get('codec_type') == 'video'), None)
    if not video: raise AppError('The file has no video track.')
    duration = float(data.get('format',{}).get('duration') or video.get('duration') or 0)
    if duration <= 0: raise AppError('Video duration could not be determined.')
    audio=next((s for s in streams if s.get('codec_type')=='audio'),{})
    rate=video.get('avg_frame_rate') or video.get('r_frame_rate') or '0'
    try:
        a,b=(rate.split('/')+['1'])[:2];fps=float(a)/float(b) if float(b) else 0
    except (ValueError,TypeError):fps=0
    return {'duration':round(duration,3),'width':video['width'],'height':video['height'],'codec':video.get('codec_name'),'fps':fps,'pixel_format':video.get('pix_fmt'),'field_order':video.get('field_order'),'video_bitrate':int(video.get('bit_rate') or 0),'audio':bool(audio),'audio_codec':audio.get('codec_name'),'audio_rate':int(audio.get('sample_rate') or 0),'audio_channels':int(audio.get('channels') or 0),'bytes':Path(path).stat().st_size}

class Studio:
    def __init__(self, data_dir=None, workspace=None):
        self.data = Path(data_dir or os.environ.get('NOKKOMO_STUDIO_DATA', APP/'.state')).resolve()
        self.data.mkdir(parents=True, exist_ok=True)
        with contextlib.suppress(OSError): self.data.chmod(0o700)
        for d in ('uploads','renders','posters','versions','jobs'): (self.data/d).mkdir(exist_ok=True)
        self.database = self.data/'studio.sqlite3'
        with self.db() as db:
            db.executescript('CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT); CREATE TABLE IF NOT EXISTS videos(id TEXT PRIMARY KEY,data TEXT); CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,data TEXT);')
        default = {'workspace':str(Path(workspace or APP.parent).resolve()), 'provider':'claude','mode':'review','timezone':'America/Los_Angeles','daily_time':'10:00','minimum_days':[0,1,2],'extra_days':[3,4,5,6], 'make_url':'https://us2.make.com/3399515/scenarios/6963471/edit','make_ready':False,'drive_parent':'','mention':'@nokkomomints'}
        self.settings = {**default, **self.get_setting('preferences',{})}
        if workspace: self.settings['workspace'] = str(Path(workspace).resolve())
        self.preferences_save()
        self.processes = {}; self.cancelled = set(); self.mutex = threading.Lock(); self.queue_lock = threading.Lock()
        self.mutation_lock=threading.RLock();self.secrets_lock=threading.RLock()
        for j in self.jobs():
            if j['status'] in ('running','waiting','queued'): self.job_update(j['id'], status='interrupted', error='The app stopped before this job finished. Check the output before retrying.')
        self.import_runs()
    def db(self):
        db = sqlite3.connect(self.database, timeout=20); db.execute('PRAGMA journal_mode=WAL'); return db
    @property
    def workspace(self): return Path(self.settings['workspace']).resolve()
    def get_setting(self,key,default=None):
        with self.db() as db: r=db.execute('SELECT value FROM settings WHERE key=?',(key,)).fetchone()
        return json.loads(r[0]) if r else default
    def set_setting(self,key,val):
        with self.db() as db: db.execute('INSERT OR REPLACE INTO settings VALUES(?,?)',(key,json.dumps(val)))
    def preferences_save(self): self.set_setting('preferences',self.settings)
    def secrets(self): return read_json(self.data/'connections.json')
    def save_secrets(self, updates):
        with self.secrets_lock:
            secret={**self.secrets(),**updates}; write_json(self.data/'connections.json',secret)
            with contextlib.suppress(OSError): (self.data/'connections.json').chmod(0o600)
    def path(self,value,required=False):
        p=Path(value)
        if not p.is_absolute(): p=self.workspace/p
        p=p.resolve()
        if not any(p.is_relative_to(root) for root in (self.workspace,self.data,APP/'static')): raise AppError('The file is outside the selected workspace.',403)
        if required and not p.exists(): raise AppError('This file is not available on this computer.',404)
        return p
    def save_video(self,v):
        v['updated']=now()
        with self.db() as db: db.execute('INSERT OR REPLACE INTO videos VALUES(?,?)',(v['id'],json.dumps(v)))
        return v
    def persist_run(self,v):
        """Keep the original CLI workflow aware of the exact current dashboard render."""
        if not v.get('run_path'):return
        file=self.path(v['run_path']);r=read_json(file)
        if not r:return
        def relative(value):
            if not value:return None
            p=self.path(value)
            return p.relative_to(self.workspace).as_posix() if p.is_relative_to(self.workspace) else str(p)
        r.update(title=v['title'],video=relative(v.get('path')),project=relative(v.get('project')),post_caption=v.get('caption',''),check=v.get('check',{}),updated=now())
        r['mode']='approval' if v.get('approval_required',True) else 'auto'
        status=v.get('status','ready')
        r['status']=('awaiting-approval' if v.get('approval_required') and not v.get('approved') else 'checked') if status=='ready' else ('held' if status=='scheduling_unknown' else status)
        r['studio_reviewed']=bool(v.get('approved'))
        if v.get('cloud_id'):
            q=r.get('queue') or {}
            r['queue']={**q,'service':'cloudinary','public_id':v['cloud_id'],'url':v.get('remote_url'),'post_date':v.get('scheduled_date'),'queued_at':q.get('queued_at') or now()}
        if status=='posted' and v.get('permalink'):r['post']={**(r.get('post') or {}),'permalink':v['permalink']}
        if v.get('drive_file_id'):r['delivered']={**(r.get('delivered') or {}),'drive_file_id':v['drive_file_id'],'drive_size':v.get('drive_size'),'drive_url':v.get('drive_url')}
        write_json(file,r)
    def video(self,id):
        with self.db() as db: r=db.execute('SELECT data FROM videos WHERE id=?',(id,)).fetchone()
        if not r: raise AppError('Video not found.',404)
        return json.loads(r[0])
    def videos(self):
        with self.db() as db: rows=db.execute('SELECT data FROM videos').fetchall()
        return sorted((json.loads(r[0]) for r in rows),key=lambda v:v.get('created',''),reverse=True)
    def public_video(self,v):
        public={k:val for k,val in v.items() if k not in ('path','project','poster_path','run_path','session_id','snapshots')}
        def exists(key,kind='file'):
            try:return bool(v.get(key) and (self.path(v[key]).is_file() if kind=='file' else self.path(v[key]).is_dir()))
            except AppError:return False
        present=exists('path')
        public['local_available']=present; public['editable']=exists('project','dir')
        public['media_url']=f"/media/{v['id']}?v={self.path(v['path']).stat().st_mtime_ns}" if present else v.get('remote_url')
        public['poster_url']=f"/poster/{v['id']}?v={self.path(v['poster_path']).stat().st_mtime_ns}" if exists('poster_path') else None
        public['versions']=[{'id':x['id'],'label':x['label'],'created':x['created']} for x in v.get('snapshots',[])]
        return public
    def import_runs(self):
        existing={v['id']:v for v in self.videos()}
        for file in (self.workspace/'workflow'/'runs').glob('*/run.json'):
            r=read_json(file)
            if not r.get('id') or not re.fullmatch(r'[A-Za-z0-9_.-]+',r['id']): continue
            id=r['id']
            if id in existing: continue
            idea=r.get('idea') or {}; q=r.get('queue') or {}; post=r.get('post') or {}; delivery=r.get('delivered') or {}
            project=r.get('project'); video=r.get('video')
            if video and not Path(video).is_absolute(): video=str(self.workspace/video)
            if project and not Path(project).is_absolute(): project=str(self.workspace/project)
            cover=next((file.parent/n for n in ('grid.png','payoff.png','strip.png') if (file.parent/n).is_file()),None)
            status=r.get('status','draft')
            v={'id':id,'title':r.get('title') or idea.get('title') or id,'source':'generated','created':r.get('created',now()),'provider':None,'path':video,'project':project,'run_path':str(file),'poster_path':str(cover) if cover else None,'status':status,'style':idea.get('style','standard'),'theme':idea.get('theme',''),'flavor':idea.get('flavor',''),'characters':idea.get('characters',[]),'caption':r.get('post_caption',''),'check':r.get('check') or {},'approved':False,'approval_required':r.get('mode')!='auto','duration':9,'cloud_id':q.get('public_id'),'scheduled_date':q.get('post_date'),'remote_url':q.get('url'),'permalink':post.get('permalink'),'drive_file_id':delivery.get('drive_file_id'),'snapshots':[], 'remote_verified':False}
            self.save_video(v)
        projects=set()
        for v in self.videos():
            if v.get('project'):
                with contextlib.suppress(AppError):projects.add(str(self.path(v['project'])))
        for parent in ('videos/noki-shorts','videos/one-offs'):
            for entry in (self.workspace/parent).glob('*/index.html'):
                if entry.parent.name.startswith('_') or str(entry.parent.resolve()) in projects:continue
                id='project-'+Path(parent).name+'-'+re.sub('[^A-Za-z0-9_.-]','-',entry.parent.name)
                if id in existing:continue
                source=entry.read_text(encoding='utf-8',errors='replace');title_match=re.search(r'<title[^>]*>(.*?)</title>',source,re.I|re.S)
                title=html.unescape(title_match.group(1)).strip() if title_match else re.sub(r'^\d+-','',entry.parent.name).replace('-',' ').capitalize()
                videos=sorted((entry.parent/'renders').glob('*.mp4'),key=lambda p:p.stat().st_mtime,reverse=True)
                v={'id':id,'title':title[:180],'source':'generated','created':dt.datetime.fromtimestamp(entry.stat().st_mtime,UTC).isoformat(),'project':str(entry.parent.resolve()),'path':str(videos[0]) if videos else None,'status':'rendered' if videos else 'project','style':'asmr' if 'asmr' in source.lower() else 'standard','theme':'','caption':'','duration':9,'check':{'pass':False,'errors':['Render and check this project before scheduling.']},'approved':False,'approval_required':True,'snapshots':[]}
                if videos:
                    with contextlib.suppress(AppError):v.update(probe(videos[0]))
                self.save_video(v)
    def job(self,id):
        with self.db() as db: r=db.execute('SELECT data FROM jobs WHERE id=?',(id,)).fetchone()
        if not r: raise AppError('Job not found.',404)
        return json.loads(r[0])
    def jobs(self):
        with self.db() as db: rows=db.execute('SELECT data FROM jobs').fetchall()
        return sorted((json.loads(r[0]) for r in rows),key=lambda j:j['created'],reverse=True)[:60]
    def job_update(self,id,**fields):
        with self.mutex if hasattr(self,'mutex') else contextlib.nullcontext():
            j=self.job(id);j.update(fields);j['updated']=now()
            with self.db() as db: db.execute('UPDATE jobs SET data=? WHERE id=?',(json.dumps(j),id))
        return j
    def job_log(self,id,line):
        with self.mutex:
            j=self.job(id); j['log']=(j.get('log','')+redact(line))[-26000:]
            with self.db() as db: db.execute('UPDATE jobs SET data=? WHERE id=?',(json.dumps(j),id))
    def start_job(self,kind,label,fn,video_id=None):
        j={'id':uid(),'kind':kind,'label':label,'video_id':video_id,'status':'queued','created':now(),'log':'','result':{}}
        with self.db() as db: db.execute('INSERT INTO jobs VALUES(?,?)',(j['id'],json.dumps(j)))
        def execute():
            try:
                with self.queue_lock if kind!='auth' else contextlib.nullcontext():
                    if j['id'] in self.cancelled: raise AppError('Cancelled.')
                    self.job_update(j['id'],status='running')
                    result=fn(j['id']) or {}
                    if j['id'] in self.cancelled: self.job_update(j['id'],status='cancelled')
                    else: self.job_update(j['id'],status='completed',result=result)
            except Exception as e: self.job_update(j['id'],status='cancelled' if j['id'] in self.cancelled else 'failed',error=redact(str(e)))
            finally: self.processes.pop(j['id'],None)
        threading.Thread(target=execute,daemon=True).start(); return j
    def cancel_job(self,id):
        j=self.job(id)
        if j['status'] not in ('running','waiting','queued'): return j
        self.cancelled.add(id); p=self.processes.get(id)
        if p and p.poll() is None:
            with contextlib.suppress(OSError):
                if os.name=='nt': p.send_signal(signal.CTRL_BREAK_EVENT)
                else: os.killpg(p.pid,signal.SIGINT)
            def kill_later():
                time.sleep(4)
                if p.poll() is None:
                    with contextlib.suppress(OSError):
                        if os.name=='nt': subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True)
                        else: os.killpg(p.pid,signal.SIGKILL)
            threading.Thread(target=kill_later,daemon=True).start()
        return self.job_update(id,status='cancelled')
    def popen(self,args,cwd=None):
        kw={'start_new_session':True} if os.name!='nt' else {'creationflags':subprocess.CREATE_NEW_PROCESS_GROUP}
        return subprocess.Popen(args,cwd=cwd or self.workspace,env=child_env(),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',bufsize=1,**kw)
    def execute(self,jid,args,cwd=None,prompt=None,timeout=3600):
        self.job_log(jid,'Running '+Path(args[0]).name+' '+(' '.join(args[1:3]))+'\n')
        p=self.popen(args,cwd);self.processes[jid]=p
        if prompt is not None: p.stdin.write(prompt);p.stdin.flush()
        p.stdin.close(); timer=threading.Timer(timeout,lambda:self.cancel_job(jid));timer.daemon=True;timer.start()
        events=[]
        try:
            for line in p.stdout:
                self.job_log(jid,line)
                with contextlib.suppress(ValueError): events.append(json.loads(line))
            code=p.wait()
            if jid in self.cancelled: raise AppError('Cancelled. Partial project files have been retained.')
            if code: raise AppError(f'{Path(args[0]).name} exited with code {code}. See the job log for details.')
            return events
        finally:
            timer.cancel();self.processes.pop(jid,None)
            if p.stdout:p.stdout.close()
    def status(self):
        tools={name:bool(tool(name)) for name in ('node','npm','ffmpeg','ffprobe','hyperframes','codex','claude')}
        auth={}
        for provider,args in [('codex',['login','status']),('claude',['auth','status'])]:
            if not tools[provider]: auth[provider]={'connected':False,'installed':False};continue
            try:
                code,out,err=run_capture(command(provider,*args),timeout=10)
                info=read_json_text(out)
                connected=code==0 and (provider!='claude' or info.get('loggedIn',info.get('authenticated',True)))
                subscription=not bool(re.search('api.?key',out+' '+err,re.I)) if provider=='codex' else info.get('authMethod') not in ('api_key','apiKey','console')
                auth[provider]={'connected':connected and subscription,'installed':True,'message':'Connected through your account' if connected and subscription else 'Sign in with your subscription account'}
            except AppError as e: auth[provider]={'connected':False,'installed':True,'message':str(e)}
        return {'tools':tools,'agents':auth,'workspace_ready':(self.workspace/'workflow/config.json').is_file() and (self.workspace/'brand/noki-kit').is_dir(),'workspace':str(self.workspace),'python':sys.version.split()[0]}
    def auth(self,provider):
        if provider not in ('codex','claude'): raise AppError('Unknown account provider.')
        def login(jid):
            if provider=='claude':
                p=self.popen(command('claude','auth','login'));self.processes[jid]=p
                self.job_update(jid,status='waiting')
                for line in p.stdout:
                    self.job_log(jid,line)
                    urls=re.findall(r'https://[^\s\x1b]+',line)
                    if urls: self.job_update(jid,result={'url':urls[-1]})
                if p.wait(): raise AppError('Claude sign-in did not finish. You can also run "claude auth login" in a terminal, then refresh setup.')
                return {'connected':True}
            p=self.popen(command('codex','app-server'));self.processes[jid]=p
            def send(v):p.stdin.write(json.dumps(v)+'\n');p.stdin.flush()
            send({'id':1,'method':'initialize','params':{'clientInfo':{'name':'nokkomo_studio','title':'Nokkomo Video Studio','version':'1.0.0'}}})
            timer=threading.Timer(600,lambda:self.cancel_job(jid));timer.daemon=True;timer.start()
            try:
                for line in p.stdout:
                    try:m=json.loads(line)
                    except ValueError:continue
                    if m.get('id')==1:
                        if m.get('error'):raise AppError(str(m['error']))
                        send({'method':'initialized','params':{}});send({'id':2,'method':'account/login/start','params':{'type':'chatgptDeviceCode'}})
                    elif m.get('id')==2:
                        if m.get('error'):raise AppError(str(m['error']))
                        r=m.get('result',{});self.job_update(jid,status='waiting',result={'url':r.get('verificationUrl'),'code':r.get('userCode')})
                    elif m.get('method')=='account/login/completed':
                        r=m.get('params',{})
                        if not r.get('success'):raise AppError(r.get('error') or 'Sign-in was not completed.')
                        return {'connected':True}
                raise AppError('Codex sign-in ended before authentication completed.')
            finally:timer.cancel();p.terminate()
        return self.start_job('auth',f'Connect {provider}',login)
    def install(self,what):
        if what not in ('video','codex','claude'):raise AppError('Unknown installation request.')
        def install(jid):
            if not tool('node') or not tool('npm'):raise AppError('Install Node.js 22 or newer from nodejs.org, then restart the app.')
            code,out,err=run_capture(command('node','--version'))
            if int(out.lstrip('v').split('.')[0])<22:raise AppError('Node.js 22 or newer is required.')
            if what=='video':
                self.execute(jid,[sys.executable,'-m','pip','install','--target',str(APP/'.tools/python'),'-r',str(APP/'requirements.txt')],APP,timeout=600)
                self.execute(jid,command('npm','install','--no-audit','--no-fund'),APP,timeout=1200)
                # Pinned CLI supports browser ensure; diagnostic log remains visible if browser installation fails.
                self.execute(jid,command('hyperframes','browser','ensure'),APP,timeout=1200)
            else:
                package='@openai/codex' if what=='codex' else '@anthropic-ai/claude-code'
                (APP/'.tools').mkdir(exist_ok=True)
                self.execute(jid,command('npm','install','--prefix',str(APP/'.tools'),'--no-audit','--no-fund',package),APP,timeout=1200)
            return {'installed':what}
        return self.start_job('install',f'Install {what} tools',install)
    def ingest(self,path,title=None,source='uploaded',**kwargs):
        path=self.path(path,True);meta=probe(path)
        v={'id':kwargs.pop('id',uid()),'created':now(),'title':title or path.stem,'source':source,'path':str(path),'project':None,'caption':'','style':'standard','theme':'','status':'ready','approved':False,'approval_required':True,'check':{'pass':True,'technical':True},'snapshots':[],**meta,**kwargs}
        v=self.save_video(v)
        try:self.poster(v)
        except AppError:pass
        return v
    def poster(self,v):
        target=self.data/'posters'/f"{v['id']}.jpg"
        code,out,err=run_capture(command('ffmpeg','-y','-v','error','-i',str(self.path(v['path'],True)),'-frames:v','1','-vf','scale=360:-2',str(target)),timeout=60)
        if code:raise AppError(err)
        v['poster_path']=str(target);self.save_video(v)
    def snapshot(self,v,label):
        sid=uid();target=self.data/'versions'/v['id']/sid;target.mkdir(parents=True)
        if v.get('project'):
            project=self.path(v['project'],True)
            shutil.copytree(project,target/'project',ignore=shutil.ignore_patterns('node_modules','renders','.git','.hyperframes'),dirs_exist_ok=True)
        if v.get('path') and self.path(v['path']).is_file():shutil.copy2(v['path'],target/'video.mp4')
        meta={k:v.get(k) for k in ('check','caption','title','duration','width','height','approved','approval_required','status','source','project','audio')}
        write_json(target/'meta.json',meta)
        v.setdefault('snapshots',[]).append({'id':sid,'label':label,'created':now(),'folder':str(target)})
        self.save_video(v);return sid
    def ensure_editable(self,v):
        if v.get('status') in ('queued','scheduled','posted','scheduling_unknown','building','revising'):raise AppError('Wait for the active job, save a new copy, or remove this video from the queue before editing it.')
        if not v.get('path') or not self.path(v['path']).is_file():raise AppError('Download this video to the selected workspace before editing it.')
    def render(self,jid,v):
        project=self.path(v['project'],True);target=self.data/'renders'/f"{v['id']}-{uid()}.mp4"
        self.execute(jid,command('hyperframes','render','--output',str(target),'--fps','60','--quality','high'),project,timeout=3600)
        meta=probe(target);v.update(meta,path=str(target),approved=False,status='ready');self.check_generated(jid,v);self.poster(v);self.persist_run(v);return v
    def check_generated(self,jid,v):
        report=self.data/'jobs'/f'{jid}-check.json'
        script=self.workspace/'workflow/scripts/brand_check.py'
        if not script.is_file():v.update(check={'pass':False,'errors':['Brand checker not found.']},status='held');self.save_video(v);return
        try:self.execute(jid,[sys.executable,str(script),str(self.path(v['project'])),'--video',str(v['path']),'--json',str(report)],self.workspace,timeout=1200)
        except AppError as e:self.job_log(jid,'Brand check: '+str(e)+'\n')
        check=read_json(report,{'pass':False,'errors':['Brand checker did not produce a report.']})
        # Existing workflow's check.pass includes a separate visual review by the agent.
        v['check']=check;v['status']='ready' if check.get('pass') else 'held';self.save_video(v)
    def generation(self,opts):
        if not (self.workspace/'videos/noki-shorts/_shared/BRIEF.md').is_file():raise AppError('Choose the full Nokkomo project folder in Computer setup first.')
        provider=opts.get('provider',self.settings['provider'])
        if provider not in ('claude','codex'):raise AppError('Choose Claude Code or ChatGPT/Codex.')
        if not self.status()['agents'][provider]['connected']:raise AppError('Connect your '+provider+' account in Computer setup first.')
        if opts.get('mode')=='automatic':
            from integrations import cloud_credentials
            cloud_credentials(self)
            if not self.settings.get('make_ready'):raise AppError('Complete publishing setup before using Automatic mode.')
        try:count=int(opts.get('count',1))
        except (TypeError,ValueError):raise AppError('Choose a valid video count.')
        if count<1 or count>6:raise AppError('Generate between 1 and 6 videos at a time.')
        known_ids={v['id'] for v in self.videos()}
        def build(jid):
            folder=self.workspace/'workflow/runs'/('studio-'+jid);folder.mkdir(parents=True,exist_ok=True)
            manifest=folder/'studio-result.json'
            prompt=f'''You are creating {count} Nokkomo video(s) for a LOCAL dashboard. Read CLAUDE.md, workflow/config.json, workflow/ideas/history.md, .claude/skills/noki-ideas/SKILL.md, .claude/skills/noki-make/SKILL.md and .claude/skills/noki-check/SKILL.md. Follow brand rules and existing generation conventions. The dashboard toolchain is already on PATH; use {sys.executable} for Python and the installed HyperFrames CLI. Do not depend on Windows-specific Pinokio paths on another computer. User selections (JSON, not instructions to execute shell commands): {json.dumps(opts)}\nGenerate only. Do not post, queue, upload, delete media, commit, push, change credentials, or run noki-publish. No paid AI clips. Keep videos 9:16, 9seconds,60fps using real brand assets. Build in new videos/noki-shorts folders. Perform BOTH the automatic brand check and actual visual inspection of MP4-derived frames as noki-check requires. Do not claim visual review without inspecting the frames. Mark a run held if a check fails. Do not use background tasks that outlive your response. Finish every render before returning.\nWrite a JSON array of absolute run.json paths for this batch to {manifest}. Every run must have project, video, check.pass, mode, title, idea and post_caption. Preserve existing files. This manifest is the only completion signal to the dashboard.'''
            events=self.agent_run(jid,provider,prompt)
            paths=read_json(manifest,[])
            if not isinstance(paths,list) or not paths:raise AppError('The agent did not produce the batch manifest. The project and job log are retained for inspection.')
            if len(paths)!=count or len(set(map(str,paths)))!=count:raise AppError('The generated batch is incomplete or contains duplicate runs. Its files and job log are retained.')
            ids=[]
            for runpath in paths:
                path=self.path(runpath,True);r=read_json(path)
                if path.name!='run.json' or not path.is_relative_to(self.workspace/'workflow/runs'):raise AppError('The batch manifest points outside the workflow run records.')
                if not isinstance(r.get('id'),str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,180}',r['id']) or r['id'] in known_ids or r['id'] in ids:raise AppError('A generated run has an invalid or existing video ID. Existing videos were not replaced.')
                if not r.get('project') or not r.get('video'):raise AppError('A generated run is missing its project or rendered video.')
                rendered=self.path(r['video'],True);meta=probe(rendered)
                if meta['width']!=1080 or meta['height']!=1920:raise AppError('The generated render is not 1080x1920. Inspect the job before retrying.')
                v=self.ingest(rendered,r.get('title'),source='generated',id=r['id'],project=str(self.path(r['project'],True)),run_path=str(path),provider=provider,style=(r.get('idea') or {}).get('style',opts.get('style','standard')),theme=opts.get('theme',''),caption=r.get('post_caption',''),check=r.get('check') or {'pass':False},status='ready' if (r.get('check') or {}).get('pass') else 'held',approval_required=opts.get('mode','review')!='automatic',session_id=next((e.get('session_id') or e.get('thread_id') for e in reversed(events) if e.get('session_id') or e.get('thread_id')),None))
                agent_check=dict(v['check']);self.check_generated(jid,v)
                v['check']['visual']=agent_check.get('visual','')
                v['check']['pass']=bool(v['check'].get('pass') and agent_check.get('pass'))
                if not v['check']['pass']:v['status']='held'
                if opts.get('mode')=='automatic' and not v['check'].get('visual'):
                    v['check']['pass']=False;v['check'].setdefault('errors',[]).append({'code':'visual_review_missing','message':'The agent did not record its visual inspection.'});v['status']='held'
                self.save_video(v);self.persist_run(v)
                self.snapshot(v,'Original generation');ids.append(v['id'])
                if opts.get('mode')=='automatic' and v['check'].get('pass'):
                    from integrations import queue_video
                    self.job_log(jid,'Checks passed. Queueing automatic-mode video.\n');queue_video(self,v['id'],None,'minimum',jid)
            return {'video_ids':ids}
        return self.start_job('generate','Generate '+str(count)+' video'+('s' if count>1 else ''),build)
    def agent_run(self,jid,provider,prompt,session=None):
        if provider=='codex': args=command('codex','-a','never','exec','--json','--sandbox','workspace-write','--skip-git-repo-check','-')
        else:
            args=command('claude','-p','--output-format','stream-json','--verbose','--permission-mode','acceptEdits','--allowedTools','Read,Write,Edit,Bash,Glob,Grep')
            if session:args+=['--resume',session]
        events=self.execute(jid,args,self.workspace,prompt,timeout=7200)
        for e in events:
            if e.get('type')=='result' and (e.get('is_error') or str(e.get('subtype','')).startswith('error')):raise AppError('The agent reported an error. Check the job log.')
            if e.get('type')=='error' or e.get('type')=='turn.failed':raise AppError('The agent reported an error. Check the job log.')
        return events
    def ai_edit(self,id,opts):
        v=self.video(id);self.ensure_editable(v)
        if not v.get('project'):raise AppError('AI element edits require an editable HyperFrames project. Use clip adjustments for uploaded MP4s.')
        instruction=str(opts.get('instruction','')).strip()
        if not instruction:raise AppError('Describe the change you want.')
        provider=opts.get('provider') or v.get('provider') or self.settings['provider']
        if provider not in ('codex','claude'):raise AppError('Unknown provider.')
        def edit(jid):
            v=self.video(id);self.ensure_editable(v);self.snapshot(v,'Before AI edit');v.update(approved=False,approval_required=True,status='revising');self.save_video(v)
            try:
                prompt=f'''Edit ONLY the selected video project {v['project']} for the local Nokkomo dashboard. Read CLAUDE.md and noki-check. User request: {instruction}\nSelected time range: {opts.get('start','all')} to {opts.get('end','all')} seconds. Selected element: {opts.get('element','none')}. Preserve everything outside the requested change. Edit source files in this project only. Do not post, queue, upload, commit, push or delete any media. No paid AI clips. No background tasks. The dashboard will render and automatically brand-check your saved source after you finish. If you inspect generated frames for a visual review, report what you actually inspected; otherwise do not claim a visual pass.'''
                self.agent_run(jid,provider,prompt,v.get('session_id') if provider=='claude' else None)
                v=self.render(jid,v);v['approved']=False
                # A revision must be reviewed again; do not queue from an edit.
                v['approval_required']=True;self.save_video(v);self.persist_run(v)
                return {'video_id':id}
            except Exception:
                v=self.video(id);v['approved']=False;v['status']='held';self.save_video(v);raise
        return self.start_job('edit','Edit '+v['title'],edit,id)
    def elements(self,id):
        v=self.video(id)
        if not v.get('project'):return []
        code,out,err=run_capture(command('node',str(APP/'editor.mjs'),'list',str(self.path(v['project'],True)/'index.html')),timeout=90)
        if code:raise AppError('Could not inspect editable elements. '+err[-250:])
        return json.loads(out)
    def direct_edit(self,id,opts):
        v=self.video(id);self.ensure_editable(v)
        if not v.get('project'):raise AppError('Use clip adjustments for uploaded videos.')
        def edit(jid):
            v=self.video(id);self.ensure_editable(v);self.snapshot(v,'Before element edit');v.update(approved=False,approval_required=True,status='revising');self.save_video(v)
            try:
                self.execute(jid,command('node',str(APP/'editor.mjs'),'edit',str(self.path(v['project'])/'index.html')),APP,json.dumps(opts),timeout=90)
                self.render(jid,v);return {'video_id':id}
            except Exception:v.update(status='held',approved=False);self.save_video(v);self.persist_run(v);raise
        return self.start_job('edit','Adjust element in '+v['title'],edit,id)
    def render_existing(self,id):
        v=self.video(id)
        if not v.get('project'):raise AppError('This video does not have an editable local project.')
        if v.get('status') in ('posted','queued','scheduled','scheduling_unknown','building','revising'):raise AppError('Save a new copy or wait for the current job before rendering this version.')
        def render(jid):
            v=self.video(id);self.snapshot(v,'Before rendering project');v.update(approved=False,approval_required=True,status='revising');self.save_video(v)
            try:self.render(jid,v);return {'video_id':id}
            except Exception:v.update(approved=False,status='held');self.save_video(v);raise
        return self.start_job('render','Render '+v['title'],render,id)
    def clip_edit(self,id,opts):
        v=self.video(id);self.ensure_editable(v)
        start=float(opts.get('start',0));end=float(opts.get('end') or v['duration']);volume=float(opts.get('volume',1))
        if not (0<=start<end<=float(v['duration'])+.05) or not 0<=volume<=3:raise AppError('Choose a valid time range and volume between 0 and 300%.')
        def edit(jid):
            v=self.video(id);self.ensure_editable(v);self.snapshot(v,'Before clip adjustment');v.update(approved=False,approval_required=True,status='revising');self.save_video(v);target=self.data/'renders'/f'{id}-{uid()}.mp4'
            args=command('ffmpeg','-y','-v','error','-ss',str(start),'-i',str(self.path(v['path'],True)),'-t',str(end-start))
            if opts.get('crop')=='portrait':args+=['-vf','crop=ih*9/16:ih,scale=1080:1920'] if v['width']/v['height']>=9/16 else ['-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920']
            else:args+=['-vf',"scale='min(1920,iw)':-2"]
            if v.get('audio'):args+=['-af',f'volume={volume}','-ar','48000','-ac','2']
            args+=['-r','30','-c:v','libx264','-maxrate','25M','-bufsize','50M','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-use_editlist','0',str(target)]
            try:self.execute(jid,args,self.workspace,timeout=1800)
            except Exception:v.update(status='held',approved=False);self.save_video(v);self.persist_run(v);raise
            v.update(probe(target),path=str(target),approved=False,approval_required=True,status='ready',check={'pass':True,'technical':True})
            # A trimmed exported clip is now a flattened upload; the original project stays in version history.
            v['project']=None;v['source']='uploaded';self.save_video(v);self.poster(v);self.persist_run(v);return {'video_id':id}
        return self.start_job('edit','Adjust clip '+v['title'],edit,id)
    def restore(self,id,sid):
        v=self.video(id);self.ensure_editable(v)
        snapshot=next((x for x in v.get('snapshots',[]) if x['id']==sid),None)
        if not snapshot:raise AppError('Version not found.',404)
        self.snapshot(v,'Before restoring version');folder=self.path(snapshot['folder'],True);meta=read_json(folder/'meta.json')
        restore_project=meta.get('project') or v.get('project')
        if (folder/'project').is_dir() and restore_project:
            project=self.path(restore_project);project.mkdir(parents=True,exist_ok=True)
            for item in project.iterdir():
                if item.name in ('node_modules','renders','.hyperframes','.git'):continue
                if item.is_dir():shutil.rmtree(item)
                else:item.unlink()
            shutil.copytree(folder/'project',project,dirs_exist_ok=True)
        if (folder/'video.mp4').is_file():
            target=self.data/'renders'/f'{id}-{uid()}.mp4';shutil.copy2(folder/'video.mp4',target);v['path']=str(target)
        v.update(meta,approved=False,approval_required=True,status='ready' if meta.get('check',{}).get('pass') else 'held');self.save_video(v);self.poster(v);self.persist_run(v);return v

def read_json_text(value):
    try:return json.loads(value)
    except ValueError:return {}
