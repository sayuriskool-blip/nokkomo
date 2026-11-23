import importlib.util, json, os, shutil, subprocess, sys, tempfile, threading, time, unittest, urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import APP, Studio, probe, command, child_env
from unittest.mock import patch
from server import Server

@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg is required for media integration checks')
class MediaTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.workspace=self.root/'repo';(self.workspace/'workflow/runs').mkdir(parents=True)
        self.studio=Studio(self.root/'state',self.workspace);self.video=self.studio.data/'uploads/test.mp4'
        subprocess.run(command('ffmpeg','-y','-v','error','-f','lavfi','-i','color=c=blue:s=320x240:r=30','-f','lavfi','-i','sine=frequency=440','-t','1','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(self.video)),check=True)
    def tearDown(self):self.tmp.cleanup()
    def test_ingest_poster_clip_and_restore(self):
        original=self.studio.ingest(self.video,'Fixture')
        self.assertEqual(original['width'],320);self.assertTrue(Path(original['poster_path']).is_file())
        j=self.studio.clip_edit(original['id'],{'start':0.1,'end':0.8,'volume':0,'crop':'portrait'})
        for _ in range(400):
            current=self.studio.job(j['id'])
            if current['status'] in ('completed','failed'):break
            time.sleep(.05)
        self.assertEqual(current['status'],'completed',current)
        edited=self.studio.video(original['id']);self.assertEqual(edited['width'],1080);self.assertEqual(edited['height'],1920);self.assertFalse(edited['approved']);self.assertLess(edited['duration'],.85)
        previous=edited['snapshots'][0]['id'];restored=self.studio.restore(original['id'],previous)
        self.assertEqual(restored['width'],320);self.assertEqual(restored['height'],240)
    def test_http_upload_validates_real_media_and_creates_preview(self):
        server=Server(('127.0.0.1',0),self.studio);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            req=urllib.request.Request(server.base+'/api/upload',data=self.video.read_bytes(),headers={'X-Studio-Token':server.token,'X-Filename':'My own video.mp4','Content-Type':'video/mp4'})
            with urllib.request.urlopen(req,timeout=30) as response:
                self.assertEqual(response.status,201);v=json.load(response)
            self.assertTrue(v['local_available']);self.assertFalse(v['approved']);self.assertEqual(v['width'],320)
            with urllib.request.urlopen(server.base+v['poster_url']) as response:self.assertEqual(response.headers['Content-Type'],'image/jpeg')
        finally:server.shutdown();server.server_close();thread.join()
    def test_invalid_upload_leaves_no_video_record_or_partial_file(self):
        server=Server(('127.0.0.1',0),self.studio);thread=threading.Thread(target=lambda:server.serve_forever(poll_interval=.01),daemon=True);thread.start()
        try:
            req=urllib.request.Request(server.base+'/api/upload',data=b'not a video',headers={'X-Studio-Token':server.token,'X-Filename':'fake.mp4'})
            with self.assertRaises(urllib.error.HTTPError) as error:urllib.request.urlopen(req)
            self.assertEqual(error.exception.code,400);self.assertEqual(self.studio.videos(),[])
            self.assertFalse(any(p.is_dir() for p in (self.studio.data/'uploads').iterdir()))
        finally:server.shutdown();server.server_close();thread.join()
    @unittest.skipUnless((APP/'node_modules/@hyperframes/sdk').exists(),'Install npm dependencies to test the element editor')
    def test_sdk_targets_one_element_and_preserves_other_content(self):
        project=self.workspace/'project';project.mkdir();file=project/'index.html'
        file.write_text('<!doctype html><html><body><div data-composition-id="root" data-duration="1" data-width="1080" data-height="1920"><h1 id="one">Original</h1><p id="two">Keep this text</p></div></body></html>')
        first=subprocess.run(command('node',str(APP/'editor.mjs'),'list',str(file)),capture_output=True,text=True,check=True)
        elements=json.loads(first.stdout);target=next(e['id'] for e in elements if e['tag']=='h1')
        subprocess.run(command('node',str(APP/'editor.mjs'),'edit',str(file)),input=json.dumps({'element':target,'text':'Updated only this','fontSize':88}),text=True,capture_output=True,check=True)
        result=file.read_text();self.assertIn('Updated only this',result);self.assertIn('Keep this text',result);self.assertIn('88px',result)
    @unittest.skipUnless((APP/'node_modules/hyperframes/dist/cli.js').exists(),'Install npm dependencies to test the pinned brand-check integration')
    def test_brand_checker_uses_studio_pinned_cli(self):
        spec=importlib.util.spec_from_file_location('studio_test_brand_check',APP.parent/'workflow/scripts/brand_check.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        project=self.workspace/'check-project';project.mkdir()
        (project/'index.html').write_text('<!doctype html><html><body><div data-composition-id="root" data-duration="1" data-width="1080" data-height="1920" data-no-timeline>Test</div></body></html>')
        with patch.dict(os.environ,child_env()):
            facts=module.check_hyperframes(project,module.Report(),60)
        self.assertTrue(facts['ran']);self.assertIn('exit_code',facts)

if __name__=='__main__':unittest.main()
