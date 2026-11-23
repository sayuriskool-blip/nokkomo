"""HTTP contract tests. All service traffic goes to a loopback test server.

These exercise real request encoding, signatures, authentication, pagination,
queue readback, and resumable byte transfers. They are not live-provider tests.
"""
import base64, copy, hashlib, http.client, json, re, shutil, subprocess, sys
import tempfile, threading, time, unittest, urllib.parse, urllib.request
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import AppError, Studio, command, probe
from server import Server
import integrations as api

def context_parse(text):
    def split(value,separator,once=False):
        chunks=[];part='';escaped=False
        for character in value:
            if character==separator and not escaped and not (once and chunks):chunks.append(part);part='';continue
            part+=character
            escaped=not escaped if character=='\\' else False
        return chunks+[part]
    values={};parts=split(text,'|')
    for part in parts:
        pair=split(part,'=',True)
        if len(pair)==2:
            values[re.sub(r'\\(.)',r'\1',pair[0])]=re.sub(r'\\(.)',r'\1',pair[1])
    return values

class Services:
    def __init__(self):
        self.resources={};self.files={};self.sessions={};self.requests=[]
        self.uploads=0;self.drive_starts=0;self.refreshes=0;self.ignored_update=False
        self.cloud_disconnect=False;self.cloud_race=False;self.drive_partial=False
        self.drive_lost_completion=False;self.drive_fail_once=False;self.drive_bad_checksum=False
        self.drive_expire=False;self.bad_location=False;self.folder_writable=True
        self.reject_access=False;self.expected_challenge=None;self.pagination=False
        self.drive_failures=0
        service=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):self.handle_request()
            def do_POST(self):self.handle_request()
            def do_PUT(self):self.handle_request()
            def send(self,status,value=None,headers=None):
                data=json.dumps(value).encode() if value is not None else b''
                self.send_response(status);self.send_header('Content-Length',str(len(data)))
                for k,v in (headers or {}).items():self.send_header(k,v)
                self.end_headers();self.wfile.write(data)
            def handle_request(self):
                parsed=urllib.parse.urlparse(self.path);path=parsed.path;q=urllib.parse.parse_qs(parsed.query)
                body=self.rfile.read(int(self.headers.get('Content-Length','0')))
                upstream=self.headers.get('X-Test-Upstream','')
                service.requests.append((self.command,upstream,path,q,body))
                if upstream=='api.cloudinary.com':
                    if path.endswith(('/video/tags','/video/context')):
                        fields=urllib.parse.parse_qs(body.decode(),keep_blank_values=True)
                        canonical={k.removesuffix('[]'):','.join(v) for k,v in fields.items() if k not in ('signature','api_key')}
                        sign='&'.join(k+'='+canonical[k] for k in sorted(canonical))
                        if fields.get('signature')!=[hashlib.sha1((sign+'secret').encode()).hexdigest()]:return self.send(401,{'error':{'message':'Bad signature'}})
                        if not service.ignored_update:
                            for id in fields['public_ids[]']:
                                resource=service.resources[id]
                                if path.endswith('/tags'):
                                    if fields['command']!=['replace']:return self.send(400,{'error':{'message':'Use replace'}})
                                    resource['tags']=fields['tag'][0].split(',')
                                else:
                                    cx=api.cloud_context(resource)
                                    for k,v in context_parse(fields['context'][0]).items():
                                        if v:cx[k]=v
                                        else:cx.pop(k,None)
                                    resource['context']={'custom':cx}
                        return self.send(200,{'public_ids':fields['public_ids[]']})
                    if path.endswith('/video/upload') and not '/resources/' in path:
                        mime=BytesParser(policy=default).parsebytes(('Content-Type: '+self.headers['Content-Type']+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+body)
                        parts={p.get_param('name',header='content-disposition'):p.get_payload(decode=True) for p in mime.iter_parts()}
                        fields={k:v.decode() for k,v in parts.items() if k!='file'}
                        sign='&'.join(k+'='+fields[k] for k in sorted(fields) if k not in ('api_key','signature'))
                        if fields['signature']!=hashlib.sha1((sign+'secret').encode()).hexdigest() or fields['api_key']!='key':return self.send(401,{'error':{'message':'Bad signature'}})
                        id=fields['public_id']
                        if id not in service.resources:
                            service.uploads+=1;service.resources[id]={'public_id':id,'tags':fields['tags'].split(','),'context':{'custom':context_parse(fields['context'])},'secure_url':'https://res.cloudinary.com/test/video/upload/'+id+'.mp4','bytes':len(parts['file'])}
                        if service.cloud_race:
                            date=api.cloud_context(service.resources[id])['post_date'];service.resources['foreign']={'public_id':'foreign','tags':['post-'+date],'context':{}}
                        if service.cloud_disconnect:
                            service.cloud_disconnect=False;self.connection.shutdown(2);return
                        return self.send(200,service.resources[id])
                    expected='Basic '+base64.b64encode(b'key:secret').decode()
                    if self.headers.get('Authorization')!=expected:return self.send(401,{'error':{'message':'Invalid API key'}})
                    if path.endswith('/ping'):return self.send(200,{'status':'ok'})
                    if '/resources/video/tags/' in path:
                        tag=urllib.parse.unquote(path.split('/tags/')[1]);rows=[r for r in service.resources.values() if tag in r.get('tags',[])]
                        start=int(q.get('next_cursor',['0'])[0]);step=1 if service.pagination else 500
                        value={'resources':rows[start:start+step]}
                        if start+step<len(rows):value['next_cursor']=str(start+step)
                        return self.send(200,value)
                    if '/resources/video/upload/' in path:
                        id=urllib.parse.unquote(path.split('/resources/video/upload/')[1]);resource=service.resources.get(id)
                        if not resource:return self.send(404,{'error':{'message':'Not found'}})
                        if self.command=='POST' and not service.ignored_update:
                            fields=urllib.parse.parse_qs(body.decode(),keep_blank_values=True)
                            resource['tags']=list(set(resource.get('tags',[])+fields['tags'][0].split(',')));resource['context']={'custom':{**api.cloud_context(resource),**context_parse(fields['context'][0])}}
                        return self.send(200,resource)
                if upstream=='oauth2.googleapis.com':
                    fields=urllib.parse.parse_qs(body.decode())
                    if fields.get('grant_type')==['authorization_code']:
                        verifier=fields.get('code_verifier',[''])[0]
                        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
                        if not verifier or service.expected_challenge!=challenge:return self.send(400,{'error':'invalid_grant'})
                    else:service.refreshes+=1
                    service.reject_access=False
                    return self.send(200,{'access_token':'access','refresh_token':'refresh','expires_in':3600})
                if upstream=='www.googleapis.com':
                    if self.headers.get('Authorization')!='Bearer access' or service.reject_access:return self.send(401,{'error':{'message':'Expired token'}})
                    if path=='/drive/v3/files/folder':
                        return self.send(200,{'id':'folder','name':'Shared archive','mimeType':'application/vnd.google-apps.folder','capabilities':{'canAddChildren':service.folder_writable}})
                    if path=='/drive/v3/files':
                        rows=[f for f in service.files.values() if not f.get('trashed')]
                        query=q.get('q',[''])[0]
                        parent=re.search(r"'([^']+)' in parents",query);video=re.search(r"value='([^']+)'",query)
                        if parent:rows=[f for f in rows if parent[1] in f.get('parents',[])]
                        if video:rows=[f for f in rows if f.get('appProperties',{}).get('nokkomo_video_id')==video[1]]
                        start=int(q.get('pageToken',['0'])[0]);step=1 if service.pagination else 1000
                        result={'files':rows[start:start+step]}
                        if start+step<len(rows):result['nextPageToken']=str(start+step)
                        return self.send(200,result)
                    if path.startswith('/drive/v3/files/'):
                        id=path.rsplit('/',1)[-1]
                        return self.send(200,service.files[id]) if id in service.files else self.send(404,{'error':{'message':'Missing'}})
                    if path=='/upload/drive/v3/files' and self.command=='POST':
                        service.drive_starts+=1;id=str(service.drive_starts)
                        service.sessions[id]={'meta':json.loads(body),'size':int(self.headers['X-Upload-Content-Length']),'bytes':bytearray()}
                        location='https://www.googleapis.com/upload/drive/v3/session/'+id
                        if service.bad_location:location='https://example.invalid/stolen-session'
                        return self.send(200,headers={'Location':location})
                    if path.startswith('/upload/drive/v3/session/'):
                        id=path.rsplit('/',1)[-1];session=service.sessions[id]
                        if service.drive_expire:service.drive_expire=False;return self.send(404,{'error':{'message':'Expired'}})
                        if service.drive_failures:
                            service.drive_failures-=1;return self.send(503,{'error':{'message':'Offline'}})
                        if service.drive_fail_once:service.drive_fail_once=False;return self.send(503,{'error':{'message':'Temporary'}})
                        if 'file' in session:return self.send(200,session['file'])
                        content_range=self.headers.get('Content-Range','')
                        if not content_range.startswith('bytes */'):
                            match=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',content_range)
                            if not match or int(match[1])!=len(session['bytes']):return self.send(400,{'error':{'message':'Wrong byte position'}})
                            if service.drive_partial:
                                body=body[:262144];service.drive_partial=False
                            session['bytes'].extend(body)
                        length=len(session['bytes'])
                        if length==session['size']:
                            file_id='drive-'+id
                            file={**session['meta'],'id':file_id,'size':str(length),'md5Checksum':hashlib.md5(session['bytes']).hexdigest(),'webViewLink':'https://drive.google.com/file/d/'+file_id+'/view'}
                            if service.drive_bad_checksum:file['md5Checksum']='bad'
                            service.files[file_id]=file;session['file']=file
                            if service.drive_lost_completion:service.drive_lost_completion=False;return self.send(503,{'error':{'message':'Response lost after storage'}})
                            return self.send(201,file)
                        return self.send(308,headers={'Range':f'bytes=0-{length-1}'} if length else {})
                return self.send(404,{'error':{'message':'Unknown test endpoint'}})
        self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        self.base='http://127.0.0.1:'+str(self.server.server_port)
        self.thread=threading.Thread(target=lambda:self.server.serve_forever(poll_interval=.01),daemon=True);self.thread.start()
    def close(self):self.server.shutdown();self.server.server_close();self.thread.join()
    def open(self,request,timeout=120):
        parsed=urllib.parse.urlparse(request.full_url)
        if parsed.hostname not in ('api.cloudinary.com','oauth2.googleapis.com','www.googleapis.com'):raise AssertionError('Unexpected service destination')
        headers={**dict(request.headers),'X-Test-Upstream':parsed.hostname}
        rewritten=urllib.request.Request(self.base+parsed.path+('?' + parsed.query if parsed.query else ''),data=request.data,method=request.method,headers=headers)
        return urllib.request.build_opener(api.NoRedirect).open(rewritten,timeout=timeout)

class TransportTests(unittest.TestCase):
    def test_http_redirect_does_not_forward_authorization(self):
        hits=[]
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):
                hits.append(self.path)
                self.send_response(302 if self.path=='/redirect' else 200)
                self.send_header('Location','/target');self.send_header('Content-Length','0');self.end_headers()
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=lambda:server.serve_forever(poll_interval=.01),daemon=True);thread.start()
        try:
            with self.assertRaises(api.ServiceError) as error:api.http('GET',f'http://127.0.0.1:{server.server_port}/redirect',{'Authorization':'Bearer dummy'})
            self.assertEqual(error.exception.service_status,302);self.assertEqual(hits,['/redirect'])
        finally:server.shutdown();server.server_close();thread.join()
    def test_invalid_service_json_reports_a_recoverable_failure(self):
        with self.assertRaisesRegex(AppError,'invalid JSON'):api.decode_json(b'<html>Service unavailable</html>')

@unittest.skipUnless(shutil.which('ffmpeg'),'FFmpeg required')
class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);workspace=self.root/'repo';(workspace/'workflow/runs').mkdir(parents=True)
        (workspace/'workflow/config.json').write_text('{}');(workspace/'CLAUDE.md').write_text('Fixture')
        self.studio=Studio(self.root/'state',workspace);self.studio.settings.update(make_ready=True,drive_parent='folder')
        self.studio.save_secrets({'cloudinary_url':'cloudinary://key:secret@test','drive_client':{'client_id':'fixture.apps.googleusercontent.com','client_secret':'client-secret'},'drive_tokens':{'access_token':'access','refresh_token':'refresh','expires_at':time.time()+3600}})
        self.service=Services();self.open_patch=patch.object(api,'open_url',self.service.open);self.open_patch.start()
        self.path=self.studio.data/'uploads/fixture.mp4'
        subprocess.run(command('ffmpeg','-y','-v','error','-f','lavfi','-i','color=c=blue:s=320x240:r=30','-t','4','-c:v','libx264','-pix_fmt','yuv420p',str(self.path)),check=True)
        self.v=self.studio.ingest(self.path,'User video');self.v.update(approved=True,caption='A caption | with = signs and 🐧');self.studio.save_video(self.v)
    def tearDown(self):self.open_patch.stop();self.service.close();self.temp.cleanup()
    def queued(self):
        api.queue_video(self.studio,self.v['id'],'2099-12-01')
        return self.studio.video(self.v['id'])
    def archive(self):return api.archive(self.studio,self.v['id'])
    def test_signed_upload_and_queue_round_trip(self):
        v=self.queued();remote=self.service.resources[v['cloud_id']]
        self.assertEqual(remote['context']['custom']['caption'],'@nokkomomints '+self.v['caption'])
        self.assertEqual(remote['bytes'],Path(v['path']).stat().st_size);self.assertEqual(v['status'],'queued')
        self.assertTrue(v['remote_verified']);self.assertEqual(self.service.uploads,1)
    def test_dashboard_api_upload_review_schedule_reschedule_cancel_and_archive(self):
        server=Server(('127.0.0.1',0),self.studio);thread=threading.Thread(target=lambda:server.serve_forever(poll_interval=.01),daemon=True);thread.start()
        def request(path,data=None,raw=None):
            body=raw if raw is not None else json.dumps(data).encode() if data is not None else None
            req=urllib.request.Request(server.base+path,data=body,headers={'X-Studio-Token':server.token,'X-Filename':'My uploaded video.mp4'})
            with urllib.request.urlopen(req,timeout=15) as response:return json.load(response)
        def job(path,data):
            j=request(path,data)
            for _ in range(200):
                state=request('/api/state');current=next(x for x in state['jobs'] if x['id']==j['id'])
                if current['status'] in ('completed','failed'):
                    self.assertEqual(current['status'],'completed',current);return state
                time.sleep(.02)
            self.fail('API job did not finish')
        try:
            uploaded=request('/api/upload',raw=self.path.read_bytes());id=uploaded['id']
            request('/api/videos/update',{'id':id,'caption':'My own uploaded video','approve':True})
            state=job('/api/schedule',{'id':id,'date':'2099-12-01'})
            self.assertEqual(next(x for x in state['videos'] if x['id']==id)['status'],'queued')
            state=job('/api/reschedule',{'id':id,'date':'2099-12-02'})
            self.assertEqual(next(x for x in state['videos'] if x['id']==id)['scheduled_date'],'2099-12-02')
            state=job('/api/unschedule',{'id':id})
            self.assertEqual(next(x for x in state['videos'] if x['id']==id)['status'],'ready')
            state=job('/api/drive/archive',{'id':id})
            self.assertTrue(next(x for x in state['videos'] if x['id']==id)['drive_file_id'])
        finally:server.shutdown();server.server_close();thread.join()
    def test_reschedule_then_cancel_then_requeue_reuses_render(self):
        v=self.queued();api.change_queue(self.studio,v['id'],'2099-12-02')
        self.assertEqual(self.studio.video(v['id'])['scheduled_date'],'2099-12-02')
        api.change_queue(self.studio,v['id'],cancel=True)
        self.assertFalse(any(t.startswith('post-') for t in self.service.resources[v['cloud_id']]['tags']))
        api.queue_video(self.studio,v['id'],'2099-12-03');self.assertEqual(self.service.uploads,1)
    def test_ignored_reschedule_is_not_reported_successfully(self):
        v=self.queued();self.service.ignored_update=True
        with self.assertRaisesRegex(AppError,'did not confirm'):api.change_queue(self.studio,v['id'],'2099-12-02')
        self.assertEqual(self.studio.video(v['id'])['status'],'scheduling_unknown')
    def test_lost_upload_response_reconciles_without_second_upload(self):
        self.service.cloud_disconnect=True
        with self.assertRaises(AppError):self.queued()
        self.assertEqual(self.studio.video(self.v['id'])['status'],'scheduling_unknown')
        api.sync_cloud(self.studio);self.assertEqual(self.studio.video(self.v['id'])['status'],'queued');self.assertEqual(self.service.uploads,1)
    def test_date_tag_on_foreign_asset_blocks_publication_slot(self):
        self.service.resources['foreign']={'public_id':'foreign','tags':['post-2099-12-01'],'context':{}}
        with self.assertRaisesRegex(AppError,'outside Studio'):self.queued()
        self.assertEqual(self.service.uploads,0)
    def test_competing_computer_rolls_back_only_our_new_queue_entry(self):
        self.service.cloud_race=True
        with self.assertRaisesRegex(AppError,'Another computer'):self.queued()
        v=self.studio.video(self.v['id']);self.assertEqual(v['status'],'ready')
        self.assertEqual(self.service.resources['foreign']['tags'],['post-2099-12-01'])
        self.assertFalse(any(t.startswith('post-') for t in self.service.resources[v['cloud_id']]['tags']))
    def test_duplicate_run_with_legacy_public_id_is_not_uploaded_twice(self):
        self.service.resources['noki/legacy']={'public_id':'noki/legacy','tags':['noki-queue','posted'],'context':{'custom':{'run':self.v['id'],'permalink':'https://www.instagram.com/reel/fixture/'}}}
        with self.assertRaisesRegex(AppError,'remote queued or published'):self.queued()
        self.assertEqual(self.service.uploads,0);self.assertEqual(self.studio.video(self.v['id'])['status'],'posted')
    def test_pagination_does_not_miss_occupied_slot(self):
        self.service.pagination=True
        for i in range(3):self.service.resources[str(i)]={'public_id':str(i),'tags':['noki-queue','queued','post-2099-12-0'+str(i+1)],'context':{'custom':{'run':'other-'+str(i),'post_date':'2099-12-0'+str(i+1)}}}
        with self.assertRaisesRegex(AppError,'occupies'):api.queue_video(self.studio,self.v['id'],'2099-12-03')
        self.assertEqual(self.service.uploads,0)
    def test_refresh_published_permalink_and_missing_queue_asset(self):
        v=self.queued();remote=self.service.resources[v['cloud_id']]
        remote['tags']=['noki-queue','posted'];remote['context']['custom']['permalink']='https://www.instagram.com/reel/fixture/'
        api.sync_cloud(self.studio);self.assertEqual(self.studio.video(v['id'])['permalink'],remote['context']['custom']['permalink'])
        remote['tags']=['noki-queue','queued','post-2099-12-01'];v['status']='queued';self.studio.save_video(v);self.service.resources.clear()
        api.sync_cloud(self.studio);self.assertEqual(self.studio.video(v['id'])['status'],'held')
    def test_media_preflight_blocks_short_video_before_any_network(self):
        with patch.object(api,'probe',return_value={**probe(self.path),'duration':1}):
            with self.assertRaisesRegex(AppError,'3 seconds'):self.queued()
        self.assertEqual(self.service.requests,[])
    def test_caption_limit_on_requeue_is_checked_before_network(self):
        self.v['caption']=' '.join('#tag'+str(i) for i in range(31));self.studio.save_video(self.v)
        with self.assertRaisesRegex(AppError,'30 hashtags'):self.queued()
        self.assertEqual(self.service.requests,[])
    def test_cloudinary_context_caption_limit_includes_account_mention(self):
        self.v['caption']='a'*1024;self.studio.save_video(self.v)
        with self.assertRaisesRegex(AppError,'1,024'):self.queued()
        self.assertEqual(self.service.requests,[])
    def test_queue_temporarily_locks_caption_changes(self):
        # The API and direct integration calls use the same per-Studio mutation lock.
        self.assertTrue(hasattr(self.studio,'mutation_lock'))
        self.queued();server=Server(('127.0.0.1',0),self.studio)
        thread=threading.Thread(target=lambda:server.serve_forever(poll_interval=.01),daemon=True);thread.start()
        try:
            req=urllib.request.Request(server.base+'/api/videos/update',data=json.dumps({'id':self.v['id'],'caption':'changed'}).encode(),headers={'X-Studio-Token':server.token})
            with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(req)
            self.assertNotEqual(self.studio.video(self.v['id'])['caption'],'changed')
        finally:server.shutdown();server.server_close();thread.join()
    def test_drive_upload_matches_bytes_and_reuses_exact_file(self):
        first=self.archive();second=self.archive();self.assertEqual(first['url'],second['url']);self.assertEqual(self.service.drive_starts,1)
        self.assertEqual(self.studio.video(self.v['id'])['drive_md5'],hashlib.md5(self.path.read_bytes()).hexdigest())
    def test_drive_same_size_different_content_creates_new_archive(self):
        self.archive();data=self.path.read_bytes();self.path.write_bytes(bytes([data[0]^1])+data[1:]);self.archive()
        self.assertEqual(self.service.drive_starts,2)
    def test_drive_same_id_in_different_folder_is_not_reused(self):
        data=self.path.read_bytes();self.service.files['wrong']={'id':'wrong','size':str(len(data)),'md5Checksum':hashlib.md5(data).hexdigest(),'parents':['another-folder'],'appProperties':{'nokkomo_video_id':self.v['id']}}
        self.archive();self.assertEqual(self.service.drive_starts,1)
    def test_drive_shared_drive_flags_and_folder_permission(self):
        self.archive()
        folder=[x for x in self.service.requests if x[2]=='/drive/v3/files/folder'][0];self.assertEqual(folder[3]['supportsAllDrives'],['true'])
        create=[x for x in self.service.requests if x[2]=='/upload/drive/v3/files'][0];self.assertEqual(create[3]['supportsAllDrives'],['true'])
        self.service.folder_writable=False
        with self.assertRaisesRegex(AppError,'cannot upload'):self.archive()
    def test_drive_partial_acknowledgement_uses_server_byte_position(self):
        self.path.write_bytes(b'large fixture '*170000);self.service.drive_partial=True
        self.archive();self.assertEqual(self.service.drive_starts,1)
        stored=next(iter(self.service.sessions.values()))['bytes'];self.assertEqual(stored,self.path.read_bytes())
    def test_drive_lost_completion_and_transient_error_recover(self):
        self.service.drive_fail_once=True;self.service.drive_lost_completion=True
        self.archive();self.assertEqual(self.service.drive_starts,1);self.assertEqual(len(self.service.files),1)
    def test_drive_session_survives_failure_and_resumes_on_next_attempt(self):
        self.service.drive_failures=4
        with self.assertRaises(AppError):self.archive()
        self.archive();self.assertEqual(self.service.drive_starts,1);self.assertEqual(len(self.service.files),1)
    def test_publish_preparation_is_fast_start_without_edit_lists(self):
        v=self.studio.video(self.v['id']);path=api.publish_media(self.studio,v);data=path.read_bytes()
        self.assertLess(data.find(b'moov'),data.find(b'mdat'));self.assertNotIn(b'edts',data)
        self.assertTrue(self.path.exists());self.assertEqual(api.publish_media(self.studio,v),path)
    def test_parallel_queue_requests_do_not_share_a_posting_date(self):
        other={**self.v,'id':'another-video'};self.studio.save_video(other);results=[]
        def queue(id):
            try:api.queue_video(self.studio,id,'2099-12-01');results.append('queued')
            except AppError:results.append('blocked')
        threads=[threading.Thread(target=queue,args=(id,)) for id in (self.v['id'],other['id'])]
        for thread in threads:thread.start()
        for thread in threads:thread.join(timeout=10);self.assertFalse(thread.is_alive())
        self.assertCountEqual(results,['queued','blocked']);self.assertEqual(self.service.uploads,1)
    def test_malformed_cloud_listing_blocks_changes(self):
        with patch.object(api,'cloud_request',return_value={'resources':None}):
            with self.assertRaisesRegex(AppError,'complete resource list'):self.queued()
        self.assertEqual(self.service.uploads,0)
    def test_google_archive_persists_verified_size_to_original_run(self):
        folder=self.studio.workspace/'workflow/runs/fixture';folder.mkdir();run=folder/'run.json';run.write_text(json.dumps({'id':self.v['id']}))
        self.v['run_path']=str(run);self.studio.save_video(self.v);self.archive()
        saved=json.loads(run.read_text());self.assertEqual(saved['delivered']['drive_size'],self.path.stat().st_size)
    def test_drive_bad_checksum_never_marks_archive_complete(self):
        self.service.drive_bad_checksum=True
        with self.assertRaisesRegex(AppError,'verification failed'):self.archive()
        self.assertFalse(self.studio.video(self.v['id']).get('drive_file_id'))
    def test_drive_expired_session_can_be_retried_without_duplicate_file(self):
        self.service.drive_expire=True
        with self.assertRaisesRegex(AppError,'session expired'):self.archive()
        self.archive();self.assertEqual(len(self.service.files),1)
    def test_drive_unexpected_upload_host_is_rejected(self):
        self.service.bad_location=True
        with self.assertRaisesRegex(AppError,'unexpected upload endpoint'):self.archive()
    def test_drive_token_refresh_preserves_refresh_token(self):
        tokens=self.studio.secrets()['drive_tokens'];tokens.update(access_token='expired',expires_at=0);self.studio.save_secrets({'drive_tokens':tokens})
        self.archive();self.assertEqual(self.service.refreshes,1);self.assertEqual(self.studio.secrets()['drive_tokens']['refresh_token'],'refresh')
    def test_drive_401_refreshes_once_then_retries(self):
        self.service.reject_access=True;self.archive();self.assertEqual(self.service.refreshes,1)
    def test_drive_oauth_pkce_state_and_single_use_callback(self):
        url=api.drive_begin(self.studio,'http://127.0.0.1:8765')['url'];params=urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        self.service.expected_challenge=params['code_challenge'][0]
        with self.assertRaises(AppError):api.drive_callback(self.studio,'wrong','code')
        api.drive_callback(self.studio,params['state'][0],'code')
        with self.assertRaises(AppError):api.drive_callback(self.studio,params['state'][0],'code')
    def test_connection_check_is_read_only_and_does_not_claim_make_verified(self):
        result=api.check_connections(self.studio)
        self.assertEqual(result['cloudinary']['status'],'passed');self.assertEqual(result['drive']['status'],'passed');self.assertEqual(result['make']['status'],'unverified')
        self.assertFalse(any(x[0]!='GET' for x in self.service.requests));self.assertEqual(self.service.uploads,0)

if __name__=='__main__':unittest.main()
