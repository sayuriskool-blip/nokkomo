"""Cloudinary/Make-compatible queue and Google Drive archive; no direct Instagram publishing."""
from __future__ import annotations
import base64, contextlib, datetime as dt, functools, hashlib, json, os, re, secrets, threading, time
import urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from core import AppError, command, now, probe, read_json, run_capture, uid, write_json

class ServiceError(AppError):
    def __init__(self,message,code=0):super().__init__(message,502);self.service_status=code

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def open_url(request,timeout=120):
    # A redirect must not forward authorization or a resumable-upload capability.
    return urllib.request.build_opener(NoRedirect).open(request,timeout=timeout)

def wire(method,url,headers=None,body=None,timeout=120,allowed=(200,201,202,204)):
    req=urllib.request.Request(url,data=body,method=method,headers=headers or {})
    try:
        try:response=open_url(req,timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code in allowed:response=e
            else:
                with e:
                    try:
                        value=json.loads(e.read()).get('error',{})
                        message=value.get('message') or value.get('error_description') if isinstance(value,dict) else str(value)
                    except (ValueError,AttributeError):message='Request rejected.'
                raise ServiceError(f'Service returned HTTP {e.code}: {(message or "Request rejected.")[:300]}',e.code)
        with response:
            if response.status not in allowed:raise ServiceError('The service returned an unexpected HTTP response.',response.status)
            return response.status,dict(response.headers),response.read()
    except ServiceError:raise
    except (urllib.error.URLError,TimeoutError,OSError):raise ServiceError('Connection failed or timed out. Refresh the service status before retrying.')

def decode_json(content):
    try:value=json.loads(content.decode()) if content else {}
    except (ValueError,UnicodeError):raise ServiceError('The service returned an invalid JSON response. Refresh before retrying.')
    if not isinstance(value,dict):raise ServiceError('The service returned an unexpected response.')
    return value

def serialized(fn):
    @functools.wraps(fn)
    def wrapped(studio,*args,**kwargs):
        with studio.mutation_lock:return fn(studio,*args,**kwargs)
    return wrapped

def not_found(error):return getattr(error,'service_status',None)==404 or 'HTTP 404' in str(error)

def timezone(studio):
    try:return ZoneInfo(studio.settings.get('timezone','America/Los_Angeles'))
    except ZoneInfoNotFoundError:raise AppError('Timezone data is missing. Run python -m pip install tzdata, then restart Studio.')
def http(method,url,headers=None,body=None,timeout=120):
    return decode_json(wire(method,url,headers,body,timeout)[2])

def parse_cloud_url(url):
    p=urllib.parse.urlparse(str(url or '').strip())
    if p.scheme!='cloudinary' or not p.hostname or not re.fullmatch(r'[A-Za-z0-9_-]+',p.hostname) or not p.username or not p.password or p.path not in ('','/') or p.query or p.fragment:raise AppError('Enter a valid Cloudinary environment URL in Computer setup.')
    return {'cloud':p.hostname,'key':urllib.parse.unquote(p.username),'secret':urllib.parse.unquote(p.password)}
def cloud_credentials(studio):
    url=studio.secrets().get('cloudinary_url') or os.environ.get('CLOUDINARY_URL')
    if not url:
        f=Path(os.environ.get('USERPROFILE',str(Path.home())))/'.nokkomo/cloudinary.env'
        if f.is_file():
            for line in f.read_text(encoding='utf-8-sig').splitlines():
                if line.strip().startswith('CLOUDINARY_URL='):url=line.split('=',1)[1].strip().strip('\"\'')
    if not url:raise AppError('Connect Cloudinary in Computer setup first.')
    return parse_cloud_url(url)
def cloud_request(studio,method,path,fields=None,credentials=None):
    cr=credentials or cloud_credentials(studio);auth=base64.b64encode((cr['key']+':'+cr['secret']).encode()).decode()
    return http(method,f"https://api.cloudinary.com/v1_1/{cr['cloud']}/"+path,{'Authorization':'Basic '+auth,'Content-Type':'application/x-www-form-urlencoded'},urllib.parse.urlencode(fields).encode() if fields is not None else None)
def cloud_context(res):
    cx=res.get('context') or {}
    if not isinstance(cx,dict) or not isinstance(cx.get('custom',cx),dict):raise ServiceError('Cloudinary returned invalid contextual metadata.')
    return cx.get('custom',cx)
def cloud_list(studio,tag,noki_only=True):
    rows=[];cursor=None
    while True:
        params={'context':'true','tags':'true','max_results':500}
        if cursor:params['next_cursor']=cursor
        r=cloud_request(studio,'GET','resources/video/tags/'+urllib.parse.quote(tag,safe='')+'?'+urllib.parse.urlencode(params))
        if not isinstance(r.get('resources'),list) or any(not isinstance(x,dict) or not x.get('public_id') or not isinstance(x.get('tags'),list) for x in r['resources']):raise ServiceError('Cloudinary did not return a complete resource list. No scheduling changes were made.')
        rows.extend(x for x in r.get('resources',[]) if not noki_only or 'noki-queue' in (x.get('tags') or []));new_cursor=r.get('next_cursor')
        if new_cursor and new_cursor==cursor:raise ServiceError('Cloudinary repeated its pagination cursor; the queue could not be fully checked.')
        cursor=new_cursor
        if not cursor:return rows
def cloud_get(studio,public_id):
    resource=cloud_request(studio,'GET','resources/video/upload/'+urllib.parse.quote(public_id,safe='')+'?context=true&tags=true')
    if resource.get('public_id')!=public_id:raise ServiceError('Cloudinary returned an unexpected asset record.')
    return resource
def esc(v):return str(v).replace('\\','\\\\').replace('=','\\=').replace('|','\\|')
def context_string(v):return '|'.join(esc(k)+'='+esc(value) for k,value in v.items() if value is not None)
def cloud_signed(studio,endpoint,params):
    cr=cloud_credentials(studio);params={**params,'timestamp':str(int(time.time()))}
    stringify=lambda value:','.join(map(str,value)) if isinstance(value,(list,tuple)) else str(value)
    signature=hashlib.sha1(('&'.join(k+'='+stringify(params[k]) for k in sorted(params))+cr['secret']).encode()).hexdigest()
    fields={k+('[]' if isinstance(v,(list,tuple)) else ''):v for k,v in params.items()}
    fields.update(api_key=cr['key'],signature=signature)
    return http('POST',f"https://api.cloudinary.com/v1_1/{cr['cloud']}/video/"+endpoint,{'Content-Type':'application/x-www-form-urlencoded'},urllib.parse.urlencode(fields,doseq=True).encode())
def save_cloud(studio,res):
    cx=cloud_context(res);id=cx.get('run')
    if not isinstance(id,str) or not re.fullmatch(r'[A-Za-z0-9_.-]+',id):return
    try:v=studio.video(id)
    except AppError:
        v={'id':id,'title':cx.get('title') or id,'created':res.get('created_at',now()),'source':'cloud','style':'standard','theme':'','duration':res.get('duration',9),'path':None,'project':None,'check':{},'snapshots':[]}
    posted='posted' in res.get('tags',[])
    tags=res.get('tags') or [];dates=[t[5:] for t in tags if re.fullmatch(r'post-\d{4}-\d{2}-\d{2}',t)]
    try:post_date=dt.date.fromisoformat(cx.get('post_date','')).isoformat()
    except (ValueError,TypeError):post_date=None
    queued=bool(post_date and 'queued' in tags and dates==[post_date])
    v.update(cloud_id=res['public_id'],remote_url=res.get('secure_url'),scheduled_date=post_date if queued or posted else None,permalink=cx.get('permalink') or v.get('permalink'),remote_verified=True,remote_synced=now(),caption=cx.get('caption',v.get('caption','')))
    if posted:v['status']='posted';v.pop('queue_error',None);v.pop('queue_intent',None)
    elif queued:v['status']='queued';v.pop('queue_error',None);v.pop('queue_intent',None)
    elif dates or 'queued' in tags:v.update(status='scheduling_unknown',queue_error='Cloudinary tags and posting-date context disagree. Check Make before changing this queue entry.')
    elif v.get('status') in ('queued','scheduling_unknown'):v['status']='ready'
    # Refresh never invokes the repository's destructive mark_posted/sync scripts.
    studio.save_video(v);studio.persist_run(v)
@serialized
def sync_cloud(studio,jid=None):
    resources=cloud_list(studio,'queued')+cloud_list(studio,'posted')
    for r in resources:save_cloud(studio,r)
    remote_ids={r['public_id'] for r in resources}
    for v in studio.videos():
        if v.get('status') in ('queued','scheduling_unknown') and v.get('cloud_id') not in remote_ids:
            try:save_cloud(studio,cloud_get(studio,v.get('cloud_id') or 'noki/'+v['id']))
            except AppError as e:
                if not_found(e):
                    unknown=v['status']=='scheduling_unknown'
                    v.update(status='ready' if unknown else 'held',cloud_id=None,scheduled_date=None,remote_verified=True,approved=False,queue_error='The remote queue entry is missing. Check its publishing outcome before reviewing and scheduling again.');studio.save_video(v);studio.persist_run(v)
                else:raise
    studio.set_setting('cloud_sync',{'at':now(),'count':len(resources)});return {'count':len(resources)}
def next_date(studio,occupied,kind='minimum',at=None):
    if kind not in ('minimum','extra'):raise AppError('Choose a minimum or extra posting slot.')
    at=at or dt.datetime.now(timezone(studio));days=studio.settings['minimum_days'] if kind=='minimum' else studio.settings['extra_days']
    hour,minute=map(int,studio.settings['daily_time'].split(':'))
    for offset in range(366):
        day=at.date()+dt.timedelta(days=offset)
        when=dt.datetime.combine(day,dt.time(hour,minute),tzinfo=timezone(studio))
        if day.weekday() in days and day.isoformat() not in occupied and when>at+dt.timedelta(minutes=20):return day.isoformat()
    raise AppError('No open posting date was found in the next year.')
def validate_date(studio,date,at=None):
    try:
        day=dt.date.fromisoformat(date);hour,minute=map(int,studio.settings['daily_time'].split(':'));when=dt.datetime.combine(day,dt.time(hour,minute),tzinfo=timezone(studio))
    except ValueError:raise AppError('Choose a valid posting date.')
    if when<=(at or dt.datetime.now(timezone(studio)))+dt.timedelta(minutes=20):raise AppError('Choose a posting time at least 20 minutes in the future.')
    return day.isoformat()
def ensure_not_due(studio,date):
    if not date:return
    day=dt.date.fromisoformat(date);hour,minute=map(int,studio.settings['daily_time'].split(':'));when=dt.datetime.combine(day,dt.time(hour,minute),tzinfo=timezone(studio))
    if abs((when-dt.datetime.now(timezone(studio))).total_seconds())<1200:raise AppError('This video is close to its publishing time. Check Make and Instagram before changing it; the publisher may already be processing it.')
def cloud_update(studio,res,date=None,cancel=False):
    tags=[t for t in res.get('tags',[]) if not t.startswith('post-') and t not in ('queued','posted')]
    cx=cloud_context(res).copy()
    if 'noki-queue' not in tags:tags.append('noki-queue')
    public_ids=[res['public_id']]
    # Explicit tag replacement removes every previous posting date. Disable the
    # old date first so partial failures cannot leave two active posting dates.
    cloud_signed(studio,'tags',{'command':'replace','public_ids':public_ids,'tag':','.join(tags)})
    cx['post_date']='' if cancel else date
    cloud_signed(studio,'context',{'command':'add','public_ids':public_ids,'context':context_string(cx)})
    if not cancel:cloud_signed(studio,'tags',{'command':'replace','public_ids':public_ids,'tag':','.join(tags+['queued','post-'+date])})
    return cloud_get(studio,res['public_id'])
def caption_for(studio,v):
    caption=v.get('caption','').replace('\r\n','\n').replace('\r','\n').replace('\t',' ').strip();mention=studio.settings.get('mention','').strip()
    if mention and not re.search(r'(?<!\w)'+re.escape(mention)+r'(?!\w)',caption):caption=(mention+' '+caption).strip()
    if not caption or len(caption)>1024 or len(re.findall(r'#\w+',caption))>30 or re.search(r'[\x00-\x09\x0b-\x1f\x7f]',caption):raise AppError('Cloudinary queue captions allow up to 1,024 characters including the account mention, and 30 hashtags. Remove any control characters.')
    return caption

def publish_media(studio,v):
    path=studio.path(v['path'],True);meta=probe(path)
    if path.stat().st_size>100*1024*1024:raise AppError('Use an MP4 of up to 100 MB.')
    if meta['codec']!='h264':raise AppError('Convert this clip to H.264 MP4 using Clip adjustments before scheduling.')
    if not 3<=meta['duration']<=900:raise AppError('Instagram Reels must be between 3 seconds and 15 minutes. Trim or replace this clip.')
    if not 23<=meta['fps']<=60.1 or meta['width']>1920:raise AppError('Use Clip adjustments to convert this video to 23–60 FPS and at most 1920 pixels wide.')
    if meta.get('video_bitrate',0)>25_000_000:raise AppError('Use Clip adjustments to reduce this video below Instagram\'s 25 Mbps limit.')
    if meta.get('pixel_format') not in ('yuv420p','yuvj420p') or meta.get('field_order') not in (None,'unknown','progressive'):raise AppError('Use Clip adjustments to convert this video to progressive H.264 with 4:2:0 color.')
    if meta.get('audio') and (meta.get('audio_codec')!='aac' or meta.get('audio_rate',0)>48000 or meta.get('audio_channels',0)>2):raise AppError('Use Clip adjustments to convert the audio to AAC, mono/stereo, and at most 48 kHz.')
    # Remux once without changing picture/audio content: fast start, no edit lists.
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    if v.get('publish_ready_hash')==digest:return path
    target=studio.data/'renders'/('publish-'+digest+'.mp4')
    if path!=target and not target.exists():
        temp=target.with_name(target.stem+'-'+uid()+'.mp4')
        try:
            code,out,err=run_capture(command('ffmpeg','-y','-v','error','-i',str(path),'-map','0:v:0','-map','0:a:0?','-c','copy','-movflags','+faststart','-use_editlist','0',str(temp)),timeout=600)
            if code:raise AppError('Could not prepare this MP4 for Instagram. '+err[:200])
            probe(temp);temp.replace(target)
        finally:
            with contextlib.suppress(OSError):temp.unlink()
    if path!=target:v.update(path=str(target),publish_ready_hash=hashlib.sha256(target.read_bytes()).hexdigest());studio.save_video(v);studio.persist_run(v)
    return target

def upload_cloud(studio,v,date,public_id=None):
    cr=cloud_credentials(studio);path=studio.path(v['path'],True)
    if path.stat().st_size>100*1024*1024:raise AppError('This upload exceeds the app\'s 100 MB Cloudinary limit. Use a smaller MP4.')
    caption=caption_for(studio,v)
    params={'timestamp':str(int(time.time())),'public_id':public_id or 'noki/'+v['id'],'tags':'noki-queue,queued,post-'+date,'context':context_string({'caption':caption,'run':v['id'],'post_date':date,'title':v['title']}),'overwrite':'false'}
    signature=hashlib.sha1(('&'.join(k+'='+params[k] for k in sorted(params))+cr['secret']).encode()).hexdigest()
    fields={**params,'api_key':cr['key'],'signature':signature};boundary=uuid.uuid4().hex;parts=[]
    for k,value in fields.items():parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{value}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="video.mp4"\r\nContent-Type: video/mp4\r\n\r\n'.encode());parts.append(path.read_bytes());parts.append(f'\r\n--{boundary}--\r\n'.encode())
    return http('POST',f"https://api.cloudinary.com/v1_1/{cr['cloud']}/video/upload",{'Content-Type':'multipart/form-data; boundary='+boundary},b''.join(parts),600)
def confirm_queue(studio,public_id,id,date=None,cancel=False,caption=None):
    res=cloud_get(studio,public_id);cx=cloud_context(res);tags=res.get('tags') or []
    valid=res.get('public_id')==public_id and cx.get('run')==id
    valid=valid and ('posted' not in tags and not cx.get('permalink'))
    if cancel:valid=valid and 'queued' not in tags and not any(t.startswith('post-') for t in tags) and not cx.get('post_date')
    else:valid=valid and 'noki-queue' in tags and 'queued' in tags and [t for t in tags if t.startswith('post-')]==['post-'+date] and cx.get('post_date')==date and (caption is None or cx.get('caption')==caption)
    if not valid:raise AppError('Cloudinary did not confirm the requested queue change. Refresh the queue before retrying.')
    return res

@serialized
def queue_video(studio,id,date=None,kind='minimum',jid=None):
    v=studio.video(id)
    if not studio.settings.get('make_ready'):raise AppError('Confirm that your Make publishing scenario is connected and scheduled in Computer setup first.')
    if v.get('status') in ('posted','queued','scheduled','scheduling_unknown'):raise AppError('This video is already queued, posted, or has an uncertain queue result. Refresh before retrying.')
    if v.get('status') in ('building','revising'):raise AppError('Wait for generation or editing to finish before scheduling this version.')
    if not v.get('check',{}).get('pass'):raise AppError('This video is held because its checks have not passed.')
    if v.get('approval_required',True) and not v.get('approved'):raise AppError('Review this version and choose Approve before scheduling it.')
    if not v.get('path'):raise AppError('The video file is not available locally.')
    caption=caption_for(studio,v);publish_media(studio,v)
    queued=cloud_list(studio,'queued');posted=cloud_list(studio,'posted')
    duplicate=next((x for x in queued+posted if cloud_context(x).get('run')==id),None)
    if duplicate:save_cloud(studio,duplicate);raise AppError('This video already has a remote queued or published entry. Its record was refreshed.')
    occupied={cloud_context(x).get('post_date') for x in queued}
    date=validate_date(studio,date) if date else next_date(studio,occupied,kind)
    if date in occupied:raise AppError('Another video already occupies this posting date.')
    if cloud_list(studio,'post-'+date,False):raise AppError('Another Cloudinary video occupies this posting date, even if it was queued outside Studio.')
    # Content-addressed public ID permits requeueing and revisions without overwriting an earlier render.
    digest=hashlib.sha256(studio.path(v['path'],True).read_bytes()).hexdigest()[:12]
    public_id='noki/'+v['id']+'-'+digest
    existing=None
    try:existing=cloud_get(studio,public_id)
    except AppError as e:
        if not not_found(e):raise
    if existing and ('posted' in existing.get('tags',[]) or cloud_context(existing).get('permalink')):save_cloud(studio,existing);raise AppError('This exact render is already published. The record was refreshed.')
    if existing and cloud_context(existing).get('run')!=id:raise AppError('That Cloudinary asset belongs to another record. No changes were made.')
    if existing and any(t.startswith('post-') for t in existing.get('tags',[])):save_cloud(studio,existing);raise AppError('This exact render is already queued. The record was refreshed.')
    v['status']='scheduling_unknown';v['cloud_id']=public_id;v['queue_intent']={'date':date,'caption':caption};studio.save_video(v)
    try:
        if existing:
            existing['context']={'custom':{**cloud_context(existing),'caption':caption,'run':id,'title':v['title']}}
            res=cloud_update(studio,existing,date)
        else:res=upload_cloud(studio,v,date,public_id)
    except Exception:
        # Keep unknown outcome. Refresh checks the remote queue before another mutation.
        raise
    if res.get('public_id')!=public_id:raise AppError('Cloudinary returned a different asset. Refresh before retrying.')
    res=confirm_queue(studio,public_id,id,date,caption=caption)
    collisions=[x for x in cloud_list(studio,'post-'+date,False) if x['public_id']!=public_id]
    if collisions:
        cloud_update(studio,res,cancel=True);save_cloud(studio,confirm_queue(studio,public_id,id,cancel=True))
        raise AppError('Another computer took this posting date. This video was removed from the queue; choose another date.')
    save_cloud(studio,res)
    v=studio.video(id);v.update(status='queued',cloud_id=res['public_id'],remote_url=res.get('secure_url'),scheduled_date=date,remote_verified=True);studio.save_video(v);studio.persist_run(v)
    return {'video_id':id,'date':date}
@serialized
def change_queue(studio,id,date=None,cancel=False):
    v=studio.video(id)
    if not v.get('cloud_id'):raise AppError('This video has no Cloudinary queue entry.')
    current=cloud_get(studio,v['cloud_id']);cx=cloud_context(current)
    if cx.get('run')!=id:raise AppError('The remote asset does not match this video. Refresh the queue before changing it.')
    if 'posted' in current.get('tags',[]) or cx.get('permalink'):save_cloud(studio,current);raise AppError('This video is already published. The queue was refreshed.')
    ensure_not_due(studio,cx.get('post_date'))
    if not cancel:
        date=validate_date(studio,date)
        if any(cloud_context(x).get('post_date')==date and x['public_id']!=v['cloud_id'] for x in cloud_list(studio,'queued')):raise AppError('Another video occupies that date.')
        if any(x['public_id']!=v['cloud_id'] for x in cloud_list(studio,'post-'+date,False)):raise AppError('Another Cloudinary video occupies that date.')
    v.update(status='scheduling_unknown',queue_intent={'date':date,'cancel':cancel});studio.save_video(v)
    cloud_update(studio,current,date,cancel);updated=confirm_queue(studio,v['cloud_id'],id,date,cancel);save_cloud(studio,updated)
    if not cancel and any(x['public_id']!=v['cloud_id'] for x in cloud_list(studio,'post-'+date,False)):
        cloud_update(studio,updated,cancel=True);save_cloud(studio,confirm_queue(studio,v['cloud_id'],id,cancel=True))
        raise AppError('Another computer took this posting date. This video was removed from the queue; choose another date.')
    if cancel:
        v=studio.video(id);v.update(status='ready',scheduled_date=None);studio.save_video(v);studio.persist_run(v)
    return {'video_id':id,'cancelled':cancel,'date':date}

DRIVE_FIELDS='id,name,size,md5Checksum,webViewLink,parents,appProperties,trashed'

def drive_token(studio):
    with studio.secrets_lock:
        s=studio.secrets();t=s.get('drive_tokens') or {};client=s.get('drive_client') or {}
        if not t or not client.get('client_id'):raise AppError('Connect Google Drive in Computer setup first.')
        if t.get('expires_at',0)>time.time()+60 and t.get('access_token'):return t['access_token']
        if not t.get('refresh_token'):raise AppError('Reconnect Google Drive; its authorization has expired.')
        try:r=http('POST','https://oauth2.googleapis.com/token',{'Content-Type':'application/x-www-form-urlencoded'},urllib.parse.urlencode({'grant_type':'refresh_token','refresh_token':t['refresh_token'],'client_id':client['client_id'],'client_secret':client.get('client_secret','')}).encode())
        except ServiceError as e:
            if e.service_status in (400,401):raise AppError('Google Drive authorization was revoked or expired. Reconnect Google Drive.')
            raise
        if not r.get('access_token'):raise ServiceError('Google did not return an access token.')
        t.update(r,expires_at=time.time()+r.get('expires_in',3600));studio.save_secrets({'drive_tokens':t});return t['access_token']

def drive_wire(studio,method,url,headers=None,body=None,timeout=120,allowed=(200,201,204)):
    for attempt in range(2):
        try:return wire(method,url,{**(headers or {}),'Authorization':'Bearer '+drive_token(studio)},body,timeout,allowed)
        except ServiceError as e:
            if e.service_status!=401 or attempt:raise
            with studio.secrets_lock:
                tokens=studio.secrets().get('drive_tokens') or {};tokens['expires_at']=0;studio.save_secrets({'drive_tokens':tokens})

def drive_request(studio,method,path,data=None):
    return decode_json(drive_wire(studio,method,'https://www.googleapis.com/drive/v3/'+path,{'Content-Type':'application/json'},json.dumps(data).encode() if data is not None else None)[2])

@serialized
def drive_begin(studio,base_url):
    client=studio.secrets().get('drive_client') or {}
    if not client.get('client_id'):raise AppError('Add your Google Desktop OAuth client JSON in Computer setup first.')
    base=urllib.parse.urlparse(base_url)
    if base.scheme!='http' or base.hostname!='127.0.0.1' or not base.port:raise AppError('Google sign-in needs the local Studio address.')
    state=secrets.token_urlsafe(32);verifier=secrets.token_urlsafe(64)
    challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    redirect=base_url+'/oauth/drive'
    studio.set_setting('drive_oauth',{'state':state,'verifier':verifier,'at':time.time(),'redirect':redirect,'client_id':client['client_id']})
    params={'client_id':client['client_id'],'redirect_uri':redirect,'response_type':'code','scope':'https://www.googleapis.com/auth/drive','access_type':'offline','prompt':'consent','state':state,'code_challenge':challenge,'code_challenge_method':'S256'}
    return {'url':'https://accounts.google.com/o/oauth2/v2/auth?'+urllib.parse.urlencode(params)}

@serialized
def drive_callback(studio,state,code):
    pending=studio.get_setting('drive_oauth',{})
    if not pending or not state or time.time()-pending.get('at',0)>600 or not secrets.compare_digest(pending.get('state',''),state):raise AppError('This sign-in link has expired. Start Google Drive sign-in again.')
    if not code:raise AppError('Google did not return an authorization code.')
    client=studio.secrets().get('drive_client') or {}
    if client.get('client_id')!=pending.get('client_id'):raise AppError('The Google client changed. Start sign-in again.')
    studio.set_setting('drive_oauth',None)
    r=http('POST','https://oauth2.googleapis.com/token',{'Content-Type':'application/x-www-form-urlencoded'},urllib.parse.urlencode({'grant_type':'authorization_code','code':code,'code_verifier':pending['verifier'],'redirect_uri':pending['redirect'],'client_id':client['client_id'],'client_secret':client.get('client_secret','')}).encode())
    if not r.get('access_token'):raise ServiceError('Google did not return an access token.')
    r['expires_at']=time.time()+r.get('expires_in',3600);studio.save_secrets({'drive_tokens':r})

def drive_folder(studio,parent):
    if not re.fullmatch(r'[A-Za-z0-9_-]+',parent or ''):raise AppError('Choose a valid Google Drive destination folder ID in Computer setup.')
    folder=drive_request(studio,'GET','files/'+parent+'?'+urllib.parse.urlencode({'supportsAllDrives':'true','fields':'id,name,mimeType,trashed,capabilities(canAddChildren)'}))
    if folder.get('trashed') or folder.get('mimeType')!='application/vnd.google-apps.folder':raise AppError('The Drive destination is not an available folder.')
    if not folder.get('capabilities',{}).get('canAddChildren'):raise AppError('This Google account cannot upload into the selected Drive folder. Choose a writable folder or request access.')
    return folder

def drive_find(studio,id,parent,digest,size):
    # Scope identity to both the exact render and selected destination, including shared drives.
    safeid=id.replace('\\','\\\\').replace("'","\\'");page=None
    while True:
        params={'q':f"trashed = false and '{parent}' in parents and appProperties has {{ key='nokkomo_video_id' and value='{safeid}' }}",'fields':'nextPageToken,files('+DRIVE_FIELDS+')','spaces':'drive','supportsAllDrives':'true','includeItemsFromAllDrives':'true','pageSize':1000}
        if page:params['pageToken']=page
        response=drive_request(studio,'GET','files?'+urllib.parse.urlencode(params))
        for file in response.get('files',[]):
            if not file.get('trashed') and parent in file.get('parents',[]) and int(file.get('size',0))==size and file.get('md5Checksum')==digest:return file
        next_page=response.get('nextPageToken')
        if not next_page:return None
        if next_page==page:raise ServiceError('Google Drive repeated its search cursor.')
        page=next_page

def valid_upload_url(url):
    parsed=urllib.parse.urlparse(url or '')
    return parsed.scheme=='https' and parsed.netloc=='www.googleapis.com' and parsed.path.startswith('/upload/drive/v3/') and not parsed.fragment

def drive_upload(studio,v,path,parent,digest,sha,jid=None):
    size=path.stat().st_size;key='drive_upload:'+v['id']+':'+sha+':'+parent
    saved=studio.get_setting(key,{}) or {};location=saved.get('url')
    if location and not valid_upload_url(location):raise AppError('The saved Drive upload endpoint is invalid. Reconnect Drive before retrying.')
    if not location:
        metadata={'name':v['title']+'.mp4','parents':[parent],'appProperties':{'nokkomo_video_id':v['id'],'nokkomo_sha256':sha}}
        url='https://www.googleapis.com/upload/drive/v3/files?'+urllib.parse.urlencode({'uploadType':'resumable','supportsAllDrives':'true','fields':DRIVE_FIELDS})
        status,headers,body=drive_wire(studio,'POST',url,{'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(size)},json.dumps(metadata).encode(),60)
        location=next((value for key,value in headers.items() if key.lower()=='location'),None)
        if not valid_upload_url(location):raise AppError('Drive returned an unexpected upload endpoint.')
        studio.set_setting(key,{'url':location,'at':time.time()})
    offset=0;recover=bool(saved);failures=0;stalled=0
    with path.open('rb') as source:
        while True:
            if jid and jid in studio.cancelled:raise AppError('Upload cancelled. Retry Archive to Drive to resume it.')
            if recover:body=b'';content_range='bytes */'+str(size)
            else:
                source.seek(offset);body=source.read(1024*1024);content_range=f'bytes {offset}-{offset+len(body)-1}/{size}'
            try:
                status,headers,content=drive_wire(studio,'PUT',location,{'Content-Type':'video/mp4','Content-Length':str(len(body)),'Content-Range':content_range},body,120,(200,201,308))
            except ServiceError as e:
                if e.service_status==404:
                    studio.set_setting(key,None);raise AppError('The Drive upload session expired. Retry Archive to Drive to start a new session.')
                if e.service_status not in (0,408,429,500,502,503,504) or failures>=3:raise
                failures+=1;recover=True;continue
            if status in (200,201):
                file=decode_json(content)
                if not file.get('id'):raise ServiceError('Drive did not confirm a file ID.')
                if 'md5Checksum' not in file or 'size' not in file:
                    file=drive_request(studio,'GET','files/'+urllib.parse.quote(file['id'],safe='')+'?'+urllib.parse.urlencode({'fields':DRIVE_FIELDS,'supportsAllDrives':'true'}))
                if int(file.get('size',0))!=size or file.get('md5Checksum')!=digest:raise AppError('Drive upload verification failed: the stored file does not match this render. The local file is retained.')
                studio.set_setting(key,None);return file
            range_value=next((value for key,value in headers.items() if key.lower()=='range'),'')
            match=re.fullmatch(r'bytes=0-(\d+)',range_value)
            new_offset=int(match.group(1))+1 if match else 0
            if new_offset>size or new_offset<offset:raise ServiceError('Drive returned an invalid upload position.')
            stalled=stalled+1 if new_offset==offset else 0
            if stalled>3:raise ServiceError('Drive did not advance the upload. Retry Archive to Drive to resume it.')
            offset=new_offset;recover=offset==size
            if jid:studio.job_log(jid,f'Drive received {offset:,} of {size:,} bytes.\n')

@serialized
def archive(studio,id,jid=None):
    v=studio.video(id);path=studio.path(v.get('path',''),True)
    if not path.is_file():raise AppError('The video file is not available locally.')
    if v.get('status') in ('building','revising'):raise AppError('Wait for editing to finish before archiving this version.')
    parent=studio.settings.get('drive_parent');drive_folder(studio,parent)
    content=path.read_bytes();digest=hashlib.md5(content).hexdigest();sha=hashlib.sha256(content).hexdigest();size=len(content)
    file=drive_find(studio,id,parent,digest,size) or drive_upload(studio,v,path,parent,digest,sha,jid)
    # Store the exact verified version, never delete local media.
    v=studio.video(id);v.update(drive_file_id=file['id'],drive_size=size,drive_md5=digest,drive_sha256=sha,drive_url=file.get('webViewLink') or 'https://drive.google.com/file/d/'+file['id']+'/view');studio.save_video(v);studio.persist_run(v)
    return {'video_id':id,'url':v['drive_url'],'verified_bytes':size}

@serialized
def check_connections(studio,jid=None):
    result={'at':now(),'make':{'status':'unverified','message':'Studio cannot inspect Make with a scenario link alone. Check that its schedule is enabled, its connections are valid, and its latest History run succeeded.'}}
    try:
        cloud_request(studio,'GET','ping');queued=cloud_list(studio,'queued');posted=cloud_list(studio,'posted')
        result['cloudinary']={'status':'passed','queued':len(queued),'posted':len(posted),'message':'Credentials and queue reads succeeded. No publishing action was performed.'}
    except AppError as e:result['cloudinary']={'status':'failed','message':str(e)}
    try:
        folder=drive_folder(studio,studio.settings.get('drive_parent'))
        result['drive']={'status':'passed','message':'Google Drive authentication and destination upload permission confirmed.','folder':folder.get('name')}
    except AppError as e:result['drive']={'status':'failed','message':str(e)}
    studio.set_setting('connection_check',result)
    if jid:
        for name in ('cloudinary','drive','make'):studio.job_log(jid,name.title()+': '+result[name]['status']+' — '+result[name]['message']+'\n')
    return result
