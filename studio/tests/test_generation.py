"""Generation completion gates using a controlled agent, not paid API requests."""
import json, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import Studio, command
import integrations

@unittest.skipUnless(shutil.which('ffmpeg'),'FFmpeg required')
class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.workspace=self.root/'repo'
        (self.workspace/'workflow/runs').mkdir(parents=True);brief=self.workspace/'videos/noki-shorts/_shared/BRIEF.md';brief.parent.mkdir(parents=True);brief.write_text('Fixture brief')
        self.studio=Studio(self.root/'state',self.workspace);self.studio.settings['make_ready']=True
        self.studio.save_secrets({'cloudinary_url':'cloudinary://key:secret@test'})
        self.status=patch.object(self.studio,'status',return_value={'agents':{'claude':{'connected':True}}});self.status.start()
    def tearDown(self):self.status.stop();self.temp.cleanup()
    def run_job(self,agent,**opts):
        with patch.object(self.studio,'agent_run',side_effect=agent),patch.object(self.studio,'check_generated',side_effect=lambda jid,v:v.update(check={'pass':True})),patch.object(integrations,'queue_video') as queue:
            j=self.studio.generation({'provider':'claude',**opts})
            for _ in range(200):
                current=self.studio.job(j['id'])
                if current['status'] in ('completed','failed'):return current,queue.call_count
                time.sleep(.02)
            self.fail('Generation fixture did not finish')
    def output(self,jid,record=None):
        folder=self.workspace/'workflow/runs'/('studio-'+jid);project=self.workspace/'videos/noki-shorts/fixture';project.mkdir(exist_ok=True)
        (project/'index.html').write_text('<title>Fixture</title>');video=project/'fixture.mp4'
        subprocess.run(command('ffmpeg','-y','-v','error','-f','lavfi','-i','color=c=blue:s=1080x1920:r=30','-t','0.2','-c:v','libx264','-pix_fmt','yuv420p',str(video)),check=True)
        data={'id':'new-generation','title':'Fixture','project':str(project),'video':str(video),'check':{'pass':True},'post_caption':'Caption',**(record or {})}
        (folder/'run.json').write_text(json.dumps(data));(folder/'studio-result.json').write_text(json.dumps([str(folder/'run.json')]))
    def test_successful_agent_without_manifest_does_not_complete(self):
        j,queued=self.run_job(lambda *args:[])
        self.assertEqual(j['status'],'failed');self.assertIn('manifest',j['error']);self.assertEqual(queued,0)
    def test_incomplete_batch_does_not_claim_success(self):
        def agent(jid,*args):self.output(jid);return []
        j,queued=self.run_job(agent,count=2)
        self.assertEqual(j['status'],'failed');self.assertIn('incomplete',j['error']);self.assertEqual(queued,0)
    def test_agent_cannot_overwrite_existing_video_id(self):
        self.studio.save_video({'id':'new-generation','title':'Keep original'})
        def agent(jid,*args):self.output(jid);return []
        j,queued=self.run_job(agent)
        self.assertEqual(j['status'],'failed');self.assertEqual(self.studio.video('new-generation')['title'],'Keep original')
    def test_automatic_mode_without_visual_review_is_held(self):
        def agent(jid,*args):self.output(jid);return []
        j,queued=self.run_job(agent,mode='automatic')
        self.assertEqual(j['status'],'completed');self.assertEqual(queued,0)
        self.assertEqual(self.studio.video('new-generation')['status'],'held')
    def test_review_mode_does_not_schedule_generated_video(self):
        def agent(jid,*args):self.output(jid,{'check':{'pass':True,'visual':'Fixture review'}});return []
        j,queued=self.run_job(agent,mode='review')
        self.assertEqual(j['status'],'completed');self.assertEqual(queued,0)
        self.assertFalse(self.studio.video('new-generation')['approved'])

if __name__=='__main__':unittest.main()
