"""Cloudinary/Make-compatible queue and Google Drive archive; no direct Instagram publishing."""
from __future__ import annotations
import base64, contextlib, datetime as dt, hashlib, json, os, re, secrets, threading, time
import urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from core import AppError, now, probe, read_json, write_json

def timezone(studio):
    try:return ZoneInfo(studio.settings.get('timezone','America/Los_Angeles'))
    except ZoneInfoNotFoundError:raise AppError('Timezone data is missing. Run python -m pip install tzdata, then restart Studio.')
def http(method,url,headers=None,body=None,timeout=120):
    req=urllib.request.Request(url,data=body,method=method,headers=headers or {})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r:
            content=r.read();return json.loads(content.decode()) if content else {}
    except urllib.error.HTTPError as e:
        try:message=json.loads(e.read()).get('error',{});message=message.get('message') if isinstance(message,dict) else str(message)
        except (ValueError,AttributeError):message='Request rejected.'
        raise AppError(f'Service returned HTTP {e.code}: {message or "Request rejected."}',502)
    except (urllib.error.URLError,TimeoutError,OSError) as e:raise AppError('Connection failed or timed out. Check service status before retrying. '+str(e),502)
def cloud_credentials(studio):
    url=os.environ.get('CLOUDINARY_URL') or studio.secrets().get('cloudinary_url')
    if not url:
        f=Path(os.environ.get('USERPROFILE',str(Path.home())))/'.nokkomo/cloudinary.env'
        if f.is_file():
            for line in f.read_text(encoding='utf-8-sig').splitlines():
                if line.startswith('CLOUDINARY_URL='):url=line.split('=',1)[1].strip().strip('\"\'')
    p=urllib.parse.urlparse(url or '')
    if p.scheme!='cloudinary' or not p.hostname or not p.username or not p.password:raise AppError('Connect Cloudinary in Computer setup first.')
    return {'cloud':p.hostname,'key':urllib.parse.unquote(p.username),'secret':urllib.parse.unquote(p.password)}
def cloud_request(studio,method,path,fields=None):
    cr=cloud_credentials(studio);auth=base64.b64encode((cr['key']+':'+cr['secret']).encode()).decode()
    return http(method,f"https://api.cloudinary.com/v1_1/{cr['cloud']}/"+path,{'Authorization':'Basic '+auth,'Content-Type':'application/x-www-form-urlencoded'},urllib.parse.urlencode(fields).encode() if fields is not None else None)
def cloud_context(res):
    cx=res.get('context') or {};return cx.get('custom',cx)
def cloud_list(studio,tag):
    rows=[];cursor=None
    while True:
        params={'context':'true','tags':'true','max_results':500}
        if cursor:params['next_cursor']=cursor
        r=cloud_request(studio,'GET','resources/video/tags/'+urllib.parse.quote(tag,safe='')+'?'+urllib.parse.urlencode(params))
        rows.extend(x for x in r.get('resources',[]) if 'noki-queue' in x.get('tags',[]));cursor=r.get('next_cursor')
        if not cursor:return rows
def cloud_get(studio,public_id):return cloud_request(studio,'GET','resources/video/upload/'+urllib.parse.quote(public_id,safe='')+'?context=true&tags=true')
def esc(v):return str(v).replace('\\','\\\\').replace('=','\\=').replace('|','\\|')
def context_string(v):return '|'.join(esc(k)+'='+esc(value) for k,value in v.items() if value is not None)
def save_cloud(studio,res):
    cx=cloud_context(res);id=cx.get('run')
    if not id:return
    try:v=studio.video(id)
    except AppError:
        v={'id':id,'title':cx.get('title') or id,'created':res.get('created_at',now()),'source':'cloud','style':'standard','theme':'','duration':res.get('duration',9),'path':None,'project':None,'check':{},'snapshots':[]}
    posted='posted' in res.get('tags',[])
    queued='queued' in res.get('tags',[]) and any(t.startswith('post-') for t in res.get('tags',[]))
    v.update(cloud_id=res['public_id'],remote_url=res.get('secure_url'),scheduled_date=cx.get('post_date') if queued or posted else None,permalink=cx.get('permalink') or v.get('permalink'),remote_verified=True,remote_synced=now(),caption=cx.get('caption',v.get('caption','')))
    if posted:v['status']='posted'
    elif queued:v['status']='queued'
    elif v.get('status') in ('queued','scheduling_unknown'):v['status']='ready'
    # Refresh never invokes the repository's destructive mark_posted/sync scripts.
    studio.save_video(v);studio.persist_run(v)
def sync_cloud(studio,jid=None):
    resources=cloud_list(studio,'queued')+cloud_list(studio,'posted')
    for r in resources:save_cloud(studio,r)
    remote_ids={r['public_id'] for r in resources}
    for v in studio.videos():
        if v.get('status')=='scheduling_unknown' and v.get('cloud_id') not in remote_ids:
            try:save_cloud(studio,cloud_get(studio,v.get('cloud_id') or 'noki/'+v['id']))
            except AppError as e:
                if 'HTTP 404' in str(e):v.update(status='ready',cloud_id=None,remote_verified=True);studio.save_video(v)
                else:raise
    studio.set_setting('cloud_sync',{'at':now(),'count':len(resources)});return {'count':len(resources)}
def next_date(studio,occupied,kind='minimum',at=None):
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
    return date
def ensure_not_due(studio,date):
    if not date:return
    day=dt.date.fromisoformat(date);hour,minute=map(int,studio.settings['daily_time'].split(':'));when=dt.datetime.combine(day,dt.time(hour,minute),tzinfo=timezone(studio))
    if abs((when-dt.datetime.now(timezone(studio))).total_seconds())<1200:raise AppError('This video is close to its publishing time. Check Make and Instagram before changing it; the publisher may already be processing it.')
def cloud_update(studio,res,date=None,cancel=False):
    tags=[t for t in res.get('tags',[]) if not t.startswith('post-') and t not in ('queued','posted')]
    cx=cloud_context(res).copy()
    if cancel:cx.pop('post_date',None)
    else:tags+=['queued','post-'+date];cx['post_date']=date
    return cloud_request(studio,'POST','resources/video/upload/'+urllib.parse.quote(res['public_id'],safe=''),{'tags':','.join(tags),'context':context_string(cx)})
def upload_cloud(studio,v,date,public_id=None):
    cr=cloud_credentials(studio);path=studio.path(v['path'],True)
    if path.stat().st_size>100*1024*1024:raise AppError('This upload exceeds the app\'s 100 MB Cloudinary limit. Use a smaller MP4.')
    caption=v.get('caption','').strip();mention=studio.settings.get('mention','').strip()
    if mention and mention not in caption:caption=(mention+' '+caption).strip()
    if not caption:raise AppError('Add a caption before scheduling.')
    if len(caption)>2200 or len(re.findall(r'#\w+',caption))>30:raise AppError('Keep captions under 2,200 characters and 30 hashtags.')
    params={'timestamp':str(int(time.time())),'public_id':public_id or 'noki/'+v['id'],'tags':'noki-queue,queued,post-'+date,'context':context_string({'caption':caption,'run':v['id'],'post_date':date,'title':v['title']}),'overwrite':'false'}
    signature=hashlib.sha1(('&'.join(k+'='+params[k] for k in sorted(params))+cr['secret']).encode()).hexdigest()
    fields={**params,'api_key':cr['key'],'signature':signature};boundary=uuid.uuid4().hex;parts=[]
    for k,value in fields.items():parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{value}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="video.mp4"\r\nContent-Type: video/mp4\r\n\r\n'.encode());parts.append(path.read_bytes());parts.append(f'\r\n--{boundary}--\r\n'.encode())
    return http('POST',f"https://api.cloudinary.com/v1_1/{cr['cloud']}/video/upload",{'Content-Type':'multipart/form-data; boundary='+boundary},b''.join(parts),600)
def queue_video(studio,id,date=None,kind='minimum',jid=None):
    v=studio.video(id)
    if not studio.settings.get('make_ready'):raise AppError('Confirm that your Make publishing scenario is connected and scheduled in Computer setup first.')
    if v.get('status') in ('posted','queued','scheduled','scheduling_unknown'):raise AppError('This video is already queued, posted, or has an uncertain queue result. Refresh before retrying.')
    if v.get('status') in ('building','revising'):raise AppError('Wait for generation or editing to finish before scheduling this version.')
    if not v.get('check',{}).get('pass'):raise AppError('This video is held because its checks have not passed.')
    if v.get('approval_required',True) and not v.get('approved'):raise AppError('Review this version and choose Approve before scheduling it.')
    if not v.get('path'):raise AppError('The video file is not available locally.')
    meta=probe(studio.path(v['path'],True))
    if meta['codec']!='h264':raise AppError('Convert this clip to H.264 MP4 using Clip adjustments before scheduling.')
    occupied={cloud_context(x).get('post_date') for x in cloud_list(studio,'queued')}
    date=validate_date(studio,date) if date else next_date(studio,occupied,kind)
    if date in occupied:raise AppError('Another video already occupies this posting date.')
    # Content-addressed public ID permits requeueing and revisions without overwriting an earlier render.
    digest=hashlib.sha256(studio.path(v['path'],True).read_bytes()).hexdigest()[:12]
    public_id='noki/'+v['id']+'-'+digest
    existing=None
    try:existing=cloud_get(studio,public_id)
    except AppError as e:
        if 'HTTP 404' not in str(e):raise
    if existing and ('posted' in existing.get('tags',[]) or cloud_context(existing).get('permalink')):save_cloud(studio,existing);raise AppError('This exact render is already published. The record was refreshed.')
    if existing and any(t.startswith('post-') for t in existing.get('tags',[])):save_cloud(studio,existing);raise AppError('This exact render is already queued. The record was refreshed.')
    v['status']='scheduling_unknown';v['cloud_id']=public_id;studio.save_video(v)
    try:
        if existing:
            mention=studio.settings.get('mention','').strip();caption=v.get('caption','').strip()
            if mention and mention not in caption:caption=(mention+' '+caption).strip()
            if not caption or len(caption)>2200:raise AppError('Add a caption of up to 2,200 characters before scheduling.')
            existing.setdefault('context',{}).setdefault('custom',cloud_context(existing).copy())['caption']=caption
            res=cloud_update(studio,existing,date)
        else:res=upload_cloud(studio,v,date,public_id)
    except Exception:
        # Keep unknown outcome. Refresh checks the remote queue before another mutation.
        raise
    save_cloud(studio,res)
    v=studio.video(id);v.update(status='queued',cloud_id=res['public_id'],remote_url=res.get('secure_url'),scheduled_date=date,remote_verified=True);studio.save_video(v);studio.persist_run(v)
    return {'video_id':id,'date':date}
def change_queue(studio,id,date=None,cancel=False):
    v=studio.video(id)
    if not v.get('cloud_id'):raise AppError('This video has no Cloudinary queue entry.')
    current=cloud_get(studio,v['cloud_id']);cx=cloud_context(current)
    if 'posted' in current.get('tags',[]) or cx.get('permalink'):save_cloud(studio,current);raise AppError('This video is already published. The queue was refreshed.')
    ensure_not_due(studio,cx.get('post_date'))
    if not cancel:
        date=validate_date(studio,date)
        if any(cloud_context(x).get('post_date')==date and x['public_id']!=v['cloud_id'] for x in cloud_list(studio,'queued')):raise AppError('Another video occupies that date.')
    updated=cloud_update(studio,current,date,cancel);save_cloud(studio,updated)
    if cancel:
        v=studio.video(id);v.update(status='ready',scheduled_date=None);studio.save_video(v);studio.persist_run(v)
    return {'video_id':id,'cancelled':cancel,'date':date}

def drive_token(studio):
    s=studio.secrets();t=s.get('drive_tokens') or {};client=s.get('drive_client') or {}
    if not t:raise AppError('Connect Google Drive in Computer setup first.')
    if t.get('expires_at',0)>time.time()+60:return t['access_token']
    if not t.get('refresh_token'):raise AppError('Reconnect Google Drive; its authorization has expired.')
    r=http('POST','https://oauth2.googleapis.com/token',{'Content-Type':'application/x-www-form-urlencoded'},urllib.parse.urlencode({'grant_type':'refresh_token','refresh_token':t['refresh_token'],'client_id':client['client_id'],'client_secret':client.get('client_secret','')}).encode())
    t.update(r,expires_at=time.time()+r.get('expires_in',3600));studio.save_secrets({'drive_tokens':t});return t['access_token']
def drive_request(studio,method,path,data=None):
    return http(method,'https://www.googleapis.com/drive/v3/'+path,{'Authorization':'Bearer '+drive_token(studio),'Content-Type':'application/json'},json.dumps(data).encode() if data is not None else None)
def drive_begin(studio,base_url):
    client=studio.secrets().get('drive_client') or {}
    if not client.get('client_id'):raise AppError('Add your Google Desktop OAuth client JSON in Computer setup first.')
    state=secrets.token_urlsafe(32);studio.set_setting('drive_oauth',{'state':state,'at':time.time(),'redirect':base_url+'/oauth/drive'})
    params={'client_id':client['client_id'],'redirect_uri':base_url+'/oauth/drive','response_type':'code','scope':'https://www.googleapis.com/auth/drive','access_type':'offline','prompt':'consent','state':state}
    return {'url':'https://accounts.google.com/o/oauth2/v2/auth?'+urllib.parse.urlencode(params)}
def drive_callback(studio,state,code):
    pending=studio.get_setting('drive_oauth',{})
    if not pending or time.time()-pending.get('at',0)>600 or not secrets.compare_digest(pending.get('state',''),state):raise AppError('This sign-in link has expired. Start Google Drive sign-in again.')
    client=studio.secrets()['drive_client']
    r=http('POST','https://oauth2.googleapis.com/token',{'Content-Type':'application/x-www-form-urlencoded'},urllib.parse.urlencode({'grant_type':'authorization_code','code':code,'redirect_uri':pending['redirect'],'client_id':client['client_id'],'client_secret':client.get('client_secret','')}).encode())
    r['expires_at']=time.time()+r.get('expires_in',3600);studio.save_secrets({'drive_tokens':r});studio.set_setting('drive_oauth',None)
def archive(studio,id):
    v=studio.video(id);path=studio.path(v.get('path',''),True)
    if not path.is_file():raise AppError('The video file is not available locally.')
    parent=studio.settings.get('drive_parent')
    if not parent:raise AppError('Choose a Drive parent folder ID in Computer setup.')
    safeid=id.replace("'","\\'")
    found=drive_request(studio,'GET','files?'+urllib.parse.urlencode({'q':f"trashed = false and appProperties has {{ key='nokkomo_video_id' and value='{safeid}' }}",'fields':'files(id,name,size,webViewLink)','spaces':'drive'}))
    if found.get('files'):
        file=found['files'][0]
        if int(file.get('size',0))!=path.stat().st_size:raise AppError('A different-sized archive exists for this video. Save a new video copy before archiving the revision.')
    else:
        token=drive_token(studio);metadata={'name':v['title']+'.mp4','parents':[parent],'appProperties':{'nokkomo_video_id':id}}
        req=urllib.request.Request('https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable&fields=id,name,size,webViewLink',data=json.dumps(metadata).encode(),method='POST',headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(path.stat().st_size)})
        try:
            with urllib.request.urlopen(req,timeout=60) as response:location=response.headers['Location']
        except (OSError,urllib.error.HTTPError) as e:raise AppError('Could not start Google Drive upload: '+str(e))
        if not location.startswith('https://www.googleapis.com/'):raise AppError('Drive returned an unexpected upload endpoint.')
        file=http('PUT',location,{'Content-Type':'video/mp4','Content-Length':str(path.stat().st_size)},path.read_bytes(),600)
    v['drive_file_id']=file['id'];v['drive_url']=file.get('webViewLink') or 'https://drive.google.com/file/d/'+file['id']+'/view';studio.save_video(v)
    return {'video_id':id,'url':v['drive_url']}
