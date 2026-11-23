import datetime as dt
import json, os, re, subprocess, sys, tempfile, threading, time, unittest
import urllib.error, urllib.request
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import Studio, AppError, child_env, probe, tool
from server import Server
import integrations as cloud

class Base(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.workspace=self.root/'repo';(self.workspace/'workflow/runs').mkdir(parents=True)
        (self.workspace/'workflow/config.json').write_text('{}');(self.workspace/'CLAUDE.md').write_text('Test project')
        self.studio=Studio(self.root/'state',self.workspace)
    def tearDown(self):self.temp.cleanup()
    def record(self,**overrides):
        v={'id':'test-video','title':'Test video','created':'2026-01-01T00:00:00Z','source':'uploaded','path':str(self.studio.data/'uploads/test.mp4'),'project':None,'status':'ready','check':{'pass':True},'approved':True,'approval_required':True,'caption':'A test caption','duration':1,'snapshots':[],**overrides}
        self.studio.save_video(v);return v

class StateTests(Base):
    def test_state_persists(self):
        self.record();new=Studio(self.root/'state',self.workspace);self.assertEqual(new.video('test-video')['title'],'Test video')
    def test_path_boundaries_and_symlinks(self):
        with self.assertRaises(AppError):self.studio.path(self.root/'other/secret')
        with self.assertRaises(AppError):self.studio.path('../../outside')
        (self.workspace/'outside').symlink_to(self.root)
        with self.assertRaises(AppError):self.studio.path(self.workspace/'outside/secret')
    def test_public_state_hides_paths(self):
        v=self.record(session_id='private-session',run_path='private-run')
        visible=self.studio.public_video(v)
        for key in ('path','project','session_id','run_path'):self.assertNotIn(key,visible)
    def test_import_retains_missing_local_media_and_review(self):
        folder=self.workspace/'workflow/runs/real-run';folder.mkdir()
        (folder/'run.json').write_text(json.dumps({'id':'real-run','title':'Imported','status':'queued','mode':'approval','video':'videos/not-present.mp4','queue':{'url':'https://res.cloudinary.com/test/video/upload/a.mp4','public_id':'noki/real-run','post_date':'2026-12-01'},'check':{'pass':True}}))
        self.studio.import_runs();v=self.studio.video('real-run')
        self.assertFalse(v['approved']);self.assertFalse(v['remote_verified']);self.assertEqual(v['status'],'queued');self.assertFalse(self.studio.public_video(v)['local_available'])
    def test_job_failure_is_persistent(self):
        def fail(jid):raise AppError('Expected failure')
        j=self.studio.start_job('test','Failure fixture',fail)
        for _ in range(100):
            if self.studio.job(j['id'])['status']=='failed':break
            time.sleep(.02)
        self.assertEqual(self.studio.job(j['id'])['error'],'Expected failure')
    def test_subscription_child_environment_does_not_mutate_parent(self):
        with patch.dict(os.environ,{'OPENAI_API_KEY':'secret','ANTHROPIC_API_KEY':'secret','PATH':os.environ['PATH']}):
            env=child_env();self.assertNotIn('OPENAI_API_KEY',env);self.assertNotIn('ANTHROPIC_API_KEY',env);self.assertEqual(os.environ['OPENAI_API_KEY'],'secret')
            self.assertEqual(env['HYPERFRAMES_NO_TELEMETRY'],'1');self.assertEqual(env['DO_NOT_TRACK'],'1')
    def test_queued_edit_is_blocked(self):
        with self.assertRaisesRegex(AppError,'queue'):self.studio.ensure_editable(self.record(status='queued'))
    def test_source_only_project_is_imported_once(self):
        folder=self.workspace/'videos/noki-shorts/01-fixture';folder.mkdir(parents=True)
        (folder/'index.html').write_text('<title>Source &amp; edit</title>')
        self.studio.import_runs();self.studio.import_runs()
        videos=self.studio.videos();self.assertEqual(len(videos),1)
        self.assertEqual(videos[0]['title'],'Source & edit');self.assertEqual(videos[0]['status'],'project')
        visible=self.studio.public_video(videos[0]);self.assertTrue(visible['editable']);self.assertFalse(visible['local_available'])
    def test_workspace_switch_tolerates_previous_project_paths(self):
        self.record(project=str(self.workspace/'videos/old'))
        self.studio.settings['workspace']=str(self.root/'new-workspace')
        self.studio.import_runs()
        self.assertFalse(self.studio.public_video(self.studio.video('test-video'))['editable'])
    def test_subscription_status_accepts_claude_oauth_with_null_key_source(self):
        with patch('core.tool',return_value=['mock']),patch('core.run_capture',side_effect=[(1,'','Not logged in'),(0,json.dumps({'loggedIn':True,'authMethod':'claude.ai','apiKeySource':None}),'')]):
            self.assertTrue(self.studio.status()['agents']['claude']['connected'])
    def test_persist_run_supports_empty_queue(self):
        folder=self.workspace/'workflow/runs/test-video';folder.mkdir()
        run=folder/'run.json';run.write_text(json.dumps({'id':'test-video','queue':None}))
        v=self.record(run_path=str(run),cloud_id='noki/test-video',scheduled_date='2099-12-01',status='queued')
        self.studio.persist_run(v);saved=json.loads(run.read_text())
        self.assertEqual(saved['queue']['post_date'],'2099-12-01');self.assertEqual(saved['status'],'queued')

class QueueTests(Base):
    def setUp(self):
        super().setUp();self.studio.settings['make_ready']=True
        (self.studio.data/'uploads/test.mp4').write_bytes(b'mocked video')
        media=patch.object(cloud,'publish_media',side_effect=lambda studio,v:Path(v['path']));media.start();self.addCleanup(media.stop)
    def at(self,value):return dt.datetime.fromisoformat(value).astimezone(cloud.timezone(self.studio))
    def test_minimum_slots_and_today_cutoff(self):
        t=self.at('2026-11-23T09:39:00-08:00')
        self.assertEqual(cloud.next_date(self.studio,set(),at=t),'2026-11-23')
        self.assertEqual(cloud.next_date(self.studio,set(),at=t+dt.timedelta(minutes=2)),'2026-11-24')
        self.assertEqual(cloud.next_date(self.studio,{'2026-11-24'},at=t+dt.timedelta(minutes=2)),'2026-11-25')
    def test_extra_days(self):
        self.assertEqual(cloud.next_date(self.studio,set(),'extra',self.at('2026-11-23T11:00:00-08:00')),'2026-11-26')
    def test_explicit_dates_reject_past(self):
        with self.assertRaises(AppError):cloud.validate_date(self.studio,'2026-11-22',self.at('2026-11-23T08:00:00-08:00'))
    def test_pacific_dst(self):
        tz=cloud.timezone(self.studio)
        self.assertEqual(dt.datetime(2026,7,1,10,tzinfo=tz).utcoffset(),dt.timedelta(hours=-7))
        self.assertEqual(dt.datetime(2026,12,1,10,tzinfo=tz).utcoffset(),dt.timedelta(hours=-8))
    def test_approval_and_brand_gates_precede_network(self):
        for fields in ({'approved':False},{'check':{'pass':False}},{'status':'posted'}):
            self.record(**fields)
            with patch.object(cloud,'cloud_list') as network:
                with self.assertRaises(AppError):cloud.queue_video(self.studio,'test-video')
                network.assert_not_called()
    def test_cancel_removes_date_tags_and_preserves_context(self):
        res={'public_id':'noki/a','tags':['noki-queue','queued','post-2026-12-01','custom'],'context':{'custom':{'caption':'hello','run':'a','post_date':'2026-12-01','extra':'keep'}}}
        with patch.object(cloud,'cloud_signed',return_value={}) as call,patch.object(cloud,'cloud_get',return_value=res):
            cloud.cloud_update(self.studio,res,cancel=True)
            tags=call.call_args_list[0].args[2];fields=call.call_args_list[1].args[2]
            self.assertEqual(tags['command'],'replace');self.assertEqual(tags['tag'],'noki-queue,custom');self.assertIn('post_date=',fields['context']);self.assertIn('extra=keep',fields['context'])
    def test_reschedule_preserves_unrelated_tags(self):
        res={'public_id':'noki/a','tags':['noki-queue','queued','post-2026-12-01','favorite'],'context':{'custom':{'caption':'hello','run':'a','post_date':'2026-12-01'}}}
        with patch.object(cloud,'cloud_signed',return_value={}) as call,patch.object(cloud,'cloud_get',return_value=res):
            cloud.cloud_update(self.studio,res,'2026-12-02')
            fields=call.call_args.args[2];self.assertIn('favorite',fields['tag']);self.assertNotIn('post-2026-12-01',fields['tag']);self.assertIn('post-2026-12-02',fields['tag'])
    def test_refresh_is_read_only_and_records_published_link(self):
        self.record(status='queued',cloud_id='noki/test-video')
        posted={'public_id':'noki/test-video','tags':['noki-queue','posted'],'secure_url':'https://res.cloudinary.com/a.mp4','context':{'custom':{'run':'test-video','permalink':'https://www.instagram.com/reel/test/'}}}
        with patch.object(cloud,'cloud_list',side_effect=[[],[posted]]),patch('subprocess.run') as process:
            cloud.sync_cloud(self.studio)
            process.assert_not_called()
        self.assertEqual(self.studio.video('test-video')['status'],'posted');self.assertTrue(self.studio.video('test-video')['remote_verified'])
    def test_uncertain_upload_is_not_silently_retried(self):
        self.record()
        with patch.object(cloud,'probe',return_value={'codec':'h264'}),patch.object(cloud,'cloud_list',return_value=[]),patch.object(cloud,'cloud_get',side_effect=AppError('Service returned HTTP 404')),patch.object(cloud,'upload_cloud',side_effect=AppError('Timed out')):
            with self.assertRaises(AppError):cloud.queue_video(self.studio,'test-video','2099-12-01')
        self.assertEqual(self.studio.video('test-video')['status'],'scheduling_unknown')
        with patch.object(cloud,'upload_cloud') as upload:
            with self.assertRaises(AppError):cloud.queue_video(self.studio,'test-video','2099-12-01')
            upload.assert_not_called()
    def test_slot_conflict_blocks_upload(self):
        self.record()
        with patch.object(cloud,'probe',return_value={'codec':'h264'}),patch.object(cloud,'cloud_list',return_value=[{'context':{'custom':{'post_date':'2099-12-01'}}}]),patch.object(cloud,'upload_cloud') as upload:
            with self.assertRaisesRegex(AppError,'occupies'):cloud.queue_video(self.studio,'test-video','2099-12-01')
            upload.assert_not_called()
    def test_unscheduled_unchanged_render_reuses_cloud_asset(self):
        import hashlib
        v=self.record();digest=hashlib.sha256(Path(v['path']).read_bytes()).hexdigest()[:12];public='noki/test-video-'+digest
        remote={'public_id':public,'secure_url':'https://res.cloudinary.com/test.mp4','tags':['noki-queue'],'context':{'custom':{'run':v['id'],'caption':'old'}}}
        updated={**remote,'tags':['noki-queue','queued','post-2099-12-01'],'context':{'custom':{'run':v['id'],'post_date':'2099-12-01','caption':'@nokkomomints A test caption'}}}
        with patch.object(cloud,'cloud_list',return_value=[]),patch.object(cloud,'cloud_get',side_effect=[remote,updated]),patch.object(cloud,'cloud_update',return_value=updated) as update,patch.object(cloud,'upload_cloud') as upload:
            cloud.queue_video(self.studio,v['id'],'2099-12-01');upload.assert_not_called();update.assert_called_once()
        self.assertEqual(self.studio.video(v['id'])['status'],'queued')
    def test_editing_video_cannot_be_queued(self):
        self.record(status='revising')
        with self.assertRaisesRegex(AppError,'editing'):cloud.queue_video(self.studio,'test-video')

class HttpTests(Base):
    def setUp(self):
        super().setUp();self.server=Server(('127.0.0.1',0),self.studio);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.url=self.server.base
    def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join();super().tearDown()
    def request(self,path,data=None,headers=None):
        req=urllib.request.Request(self.url+path,data=json.dumps(data).encode() if data is not None else None,headers=headers or {})
        return urllib.request.urlopen(req,timeout=10)
    def test_static_page_and_server_token(self):
        with self.request('/') as r:
            body=r.read().decode();self.assertIn(self.server.token,body);self.assertNotIn('__STUDIO_TOKEN__',body);self.assertIn('frame-ancestors',r.headers['Content-Security-Policy'])
    def test_missing_csrf_rejected(self):
        with self.assertRaises(urllib.error.HTTPError) as e:self.request('/api/settings',{'provider':'codex'})
        self.assertEqual(e.exception.code,403)
    def test_foreign_origin_and_dns_rebinding_rejected(self):
        for headers in ({'Origin':'https://evil.test'},{'Host':'evil.test'}):
            with self.assertRaises(urllib.error.HTTPError) as e:self.request('/api/state',headers=headers)
            self.assertEqual(e.exception.code,403)
    def test_settings_with_csrf(self):
        with self.request('/api/settings',{'provider':'codex'}, {'Content-Type':'application/json','X-Studio-Token':self.server.token}) as r:self.assertEqual(r.status,200)
        self.assertEqual(self.studio.settings['provider'],'codex')
    def test_secrets_not_in_state(self):
        self.studio.save_secrets({'cloudinary_url':'cloudinary://my-key:TOP-SECRET@my-cloud'})
        with self.request('/api/state') as r:self.assertNotIn('TOP-SECRET',r.read().decode())
    def test_static_path_traversal(self):
        with self.assertRaises(urllib.error.HTTPError) as e:self.request('/%2e%2e/core.py')
        self.assertEqual(e.exception.code,404)
    def test_range_request(self):
        path=self.studio.data/'uploads/test.mp4';path.write_bytes(b'0123456789');self.record()
        with self.request('/media/test-video',headers={'Range':'bytes=2-5'}) as r:self.assertEqual(r.status,206);self.assertEqual(r.read(),b'2345')
    def test_csv_formula_injection_is_escaped(self):
        self.record(title='=1+1')
        with self.request('/api/export') as r:self.assertIn("'=1+1",r.read().decode())
    def test_copy_preserves_relative_shared_import_location(self):
        project=self.workspace/'videos/noki-shorts/original';project.mkdir(parents=True)
        (project/'index.html').write_text('<script src="../_shared/lib.js"></script>')
        self.record(source='generated',project=str(project),status='posted')
        with self.request('/api/videos/copy',{'id':'test-video'},{'X-Studio-Token':self.server.token}) as r:copy=json.load(r)
        copied=self.studio.video(copy['id'])
        self.assertEqual(Path(copied['project']).parent,project.parent);self.assertFalse(copied['approved'])
    def test_non_object_json_is_rejected(self):
        for value in ([],None,'bad'):
            req=urllib.request.Request(self.url+'/api/settings',data=json.dumps(value).encode(),headers={'X-Studio-Token':self.server.token})
            with self.assertRaises(urllib.error.HTTPError) as error:urllib.request.urlopen(req)
            self.assertEqual(error.exception.code,400)
    def test_make_scenario_change_requires_new_confirmation(self):
        self.studio.settings['make_ready']=True
        with self.request('/api/settings',{'make_url':'https://us2.make.com/3399515/scenarios/123/edit','make_ready':True},{'X-Studio-Token':self.server.token}):pass
        self.assertFalse(self.studio.settings['make_ready'])
    def test_cloud_connection_tests_candidate_before_saving(self):
        self.studio.save_secrets({'cloudinary_url':'cloudinary://old:old@previous'})
        with patch.object(cloud,'cloud_request',side_effect=AppError('Rejected')):
            with self.assertRaises(urllib.error.HTTPError):self.request('/api/cloudinary/connect',{'url':'cloudinary://new:new@candidate'},{'X-Studio-Token':self.server.token})
        self.assertEqual(cloud.cloud_credentials(self.studio)['cloud'],'previous')
        with patch.dict(os.environ,{'CLOUDINARY_URL':'cloudinary://environment:environment@environment'}),patch.object(cloud,'cloud_request',return_value={'status':'ok'}) as request:
            with self.request('/api/cloudinary/connect',{'url':'cloudinary://new:new@candidate'},{'X-Studio-Token':self.server.token}):pass
            self.assertEqual(request.call_args.kwargs['credentials']['cloud'],'candidate')
            self.assertEqual(cloud.cloud_credentials(self.studio)['cloud'],'candidate')
    def test_new_google_client_clears_old_account_and_web_client_is_rejected(self):
        self.studio.save_secrets({'drive_client':{'client_id':'old.apps.googleusercontent.com'},'drive_tokens':{'access_token':'old-account'}})
        with self.request('/api/drive/client',{'client':{'installed':{'client_id':'new.apps.googleusercontent.com'}}},{'X-Studio-Token':self.server.token}):pass
        self.assertFalse(self.studio.secrets()['drive_tokens'])
        with self.assertRaises(urllib.error.HTTPError):self.request('/api/drive/client',{'client':{'web':{'client_id':'new.apps.googleusercontent.com'}}},{'X-Studio-Token':self.server.token})

if __name__=='__main__':unittest.main()
