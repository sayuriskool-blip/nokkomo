#!/usr/bin/env python3
"""Nokkomo Video Studio. Localhost only. Python 3.10+; no server framework required."""
from __future__ import annotations
import argparse, contextlib, csv, datetime as dt, html, io, json, mimetypes, os, re, secrets
import signal, socket, sys, threading, urllib.parse, webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from core import APP, AppError, Studio, now, uid, write_json
import integrations as cloud

MAX_UPLOAD = 100 * 1024 * 1024

class Server(ThreadingHTTPServer):
    daemon_threads=True
    allow_reuse_address=True
    def __init__(self, address, studio):
        self.studio=studio;self.token=secrets.token_urlsafe(32)
        super().__init__(address,Handler)
        self.base=f'http://127.0.0.1:{self.server_port}'

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    server_version='NokkomoStudio/1.0'
    def log_message(self, fmt,*args):
        if not self.path.startswith(('/api/state','/api/jobs','/api/setup','/oauth/')):super().log_message(fmt,*args)
    @property
    def studio(self):return self.server.studio
    def send(self,data,status=200,type='application/json; charset=utf-8',headers=None):
        if isinstance(data,(dict,list)):data=json.dumps(data,ensure_ascii=False).encode()
        elif isinstance(data,str):data=data.encode()
        self.send_response(status);self.send_header('Content-Type',type);self.send_header('Content-Length',str(len(data)))
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cache-Control','no-store' if type.startswith(('application/json','text/html')) else 'private, max-age=60')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://res.cloudinary.com; media-src 'self' blob: https://res.cloudinary.com; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        for k,v in (headers or {}).items():self.send_header(k,v)
        self.end_headers()
        if self.command!='HEAD':
            with contextlib.suppress(BrokenPipeError,ConnectionResetError):self.wfile.write(data)
    def guard(self,mutation=False):
        allowed={f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'}
        if self.headers.get('Host') not in allowed:raise AppError('Local connections only.',403)
        origin=self.headers.get('Origin')
        if origin and origin not in {self.server.base,f'http://localhost:{self.server.server_port}'}:raise AppError('Request came from another website.',403)
        if mutation and not secrets.compare_digest(self.headers.get('X-Studio-Token',''),self.server.token):raise AppError('Reload Studio before making changes.',403)
    def body(self):
        try:size=int(self.headers.get('Content-Length','0'))
        except ValueError:raise AppError('Invalid request length.')
        if not 0<=size<=1024*1024:raise AppError('Request is too large.',413)
        try:
            value=json.loads(self.rfile.read(size) or b'{}')
            if not isinstance(value,dict):raise AppError('Request must contain a JSON object.')
            return value
        except ValueError:raise AppError('Request must contain valid JSON.')
    def do_HEAD(self):self.do_GET()
    def do_GET(self):
        try:self.guard();self.get()
        except AppError as e:self.send({'error':str(e)},e.status)
        except (BrokenPipeError,ConnectionResetError):pass
        except Exception as e:self.send({'error':'Could not complete the request: '+str(e)},500)
    def do_POST(self):
        try:self.guard(True);self.post()
        except AppError as e:self.close_connection=True;self.send({'error':str(e)},e.status)
        except (BrokenPipeError,ConnectionResetError):pass
        except Exception as e:self.send({'error':'Could not complete the request: '+str(e)},500)
    def get(self):
        path=urllib.parse.urlparse(self.path).path;query=urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if path=='/api/state':
            s=self.studio;prefs=s.settings.copy();v=[s.public_video(x) for x in s.videos()]
            return self.send({'videos':v,'jobs':s.jobs(),'settings':prefs,'cloud_sync':s.get_setting('cloud_sync'),'connection_check':s.get_setting('connection_check'), 'connections':{'cloudinary':self.cloud_configured(),'drive':bool(s.secrets().get('drive_tokens'))},'portal':{'connected':False,'reason':'The portal platform and authorized access are still needed.'}})
        if path=='/api/setup':return self.send(self.studio.status())
        if path=='/api/elements':return self.send(self.studio.elements(query.get('id',[''])[0]))
        if path=='/api/export':
            stream=io.StringIO();w=csv.writer(stream);w.writerow(['title','status','scheduled_date','published_link','drive_link','portal_submission'])
            for v in self.studio.videos():
                row=[v.get(k,'') or '' for k in ('title','status','scheduled_date','permalink','drive_url')]+['Pending portal access']
                w.writerow(["'"+x if isinstance(x,str) and x.startswith(('=','+','-','@')) else x for x in row])
            return self.send(stream.getvalue(),type='text/csv; charset=utf-8',headers={'Content-Disposition':'attachment; filename="nokkomo-videos.csv"'})
        if path=='/oauth/drive':
            if query.get('error'):raise AppError('Google Drive authorization was declined.')
            cloud.drive_callback(self.studio,query.get('state',[''])[0],query.get('code',[''])[0])
            return self.send('<!doctype html><title>Drive connected</title><h1>Google Drive connected</h1><p>You can close this tab and return to Nokkomo Studio.</p>',type='text/html; charset=utf-8')
        if path.startswith(('/media/','/poster/')):
            id=path.rsplit('/',1)[-1];v=self.studio.video(id)
            key='path' if path.startswith('/media/') else 'poster_path'
            if not v.get(key):raise AppError('This file is not available on this computer.',404)
            return self.file(self.studio.path(v[key],True),range_ok=key=='path')
        if path=='/' or path=='/index.html':
            source=(APP/'static/index.html').read_text().replace('__STUDIO_TOKEN__',self.server.token)
            return self.send(source,type='text/html; charset=utf-8')
        relative=Path(urllib.parse.unquote(path).lstrip('/'));target=(APP/'static'/relative).resolve()
        if not target.is_relative_to(APP/'static') or not target.is_file():raise AppError('Page not found.',404)
        return self.file(target)
    def cloud_configured(self):
        try:cloud.cloud_credentials(self.studio);return True
        except AppError:return False
    def file(self,path,range_ok=False):
        total=path.stat().st_size;start=0;end=total-1;status=200
        range_header=self.headers.get('Range')
        if range_ok and range_header:
            match=re.fullmatch(r'bytes=(\d*)-(\d*)',range_header)
            if not match:return self.send(b'',416,headers={'Content-Range':f'bytes */{total}'})
            a,b=match.groups()
            if not a and not b:return self.send(b'',416)
            if a:start=int(a);end=min(int(b),end) if b else end
            else:start=max(0,total-int(b))
            if start>end or start>=total:return self.send(b'',416,headers={'Content-Range':f'bytes */{total}'})
            status=206
        self.send_response(status);self.send_header('Content-Type',mimetypes.guess_type(path.name)[0] or 'application/octet-stream');self.send_header('Content-Length',str(end-start+1));self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','private, max-age=60')
        if range_ok:self.send_header('Accept-Ranges','bytes')
        if status==206:self.send_header('Content-Range',f'bytes {start}-{end}/{total}')
        self.end_headers()
        if self.command=='HEAD':return
        with path.open('rb') as f:
            f.seek(start);remaining=end-start+1
            while remaining:
                data=f.read(min(1024*1024,remaining))
                if not data:break
                try:self.wfile.write(data)
                except (BrokenPipeError,ConnectionResetError):break
                remaining-=len(data)
    def post(self):
        path=urllib.parse.urlparse(self.path).path;s=self.studio
        if path=='/api/upload':return self.upload()
        data=self.body()
        protected=('/api/settings','/api/videos/update','/api/videos/restore','/api/videos/copy','/api/cloudinary/connect','/api/drive/client')
        if path in protected:
            with s.mutation_lock:return self.action(path,data)
        return self.action(path,data)
    def action(self,path,data):
        s=self.studio
        if path=='/api/settings':
            updates={k:data[k] for k in ('provider','mode','daily_time','timezone','make_url','make_ready','drive_parent','mention') if k in data}
            if 'provider' in updates and updates['provider'] not in ('codex','claude'):raise AppError('Choose an agent.')
            if 'mode' in updates and updates['mode'] not in ('review','automatic'):raise AppError('Choose a valid workflow mode.')
            if 'daily_time' in updates and not re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d',updates['daily_time']):raise AppError('Enter a valid daily time.')
            if any(k in updates and updates[k]!=s.settings[k] for k in ('daily_time','timezone','make_url')):updates['make_ready']=False
            if 'make_url' in updates and not re.match(r'^https://(?:[a-z0-9-]+\.)?make\.com/',updates['make_url']):raise AppError('Enter an HTTPS Make scenario link.')
            if 'workspace' in data:
                if any(j['status'] in ('running','queued','waiting') and j['kind']!='auth' for j in s.jobs()):raise AppError('Wait for current jobs to finish before changing the workspace.')
                workspace=Path(data['workspace']).expanduser().resolve()
                if not (workspace/'workflow/config.json').is_file() or not (workspace/'CLAUDE.md').is_file():raise AppError('Choose the Nokkomo folder containing CLAUDE.md and workflow/config.json.')
                updates['workspace']=str(workspace)
            old=dict(s.settings);s.settings.update(updates)
            try:cloud.timezone(s)
            except Exception:s.settings=old;raise
            s.preferences_save();s.set_setting('connection_check',None);s.import_runs();return self.send({'saved':True,'settings':s.settings})
        if path=='/api/choose-folder':
            try:
                import tkinter as tk
                from tkinter import filedialog
                root=tk.Tk();root.withdraw();root.attributes('-topmost',True);folder=filedialog.askdirectory(title='Choose your Nokkomo project folder');root.destroy()
                return self.send({'path':folder})
            except Exception:raise AppError('The folder picker is unavailable. Paste your Nokkomo project folder path instead.')
        if path=='/api/auth':return self.send(s.auth(data.get('provider')),202)
        if path=='/api/auth/input':
            job=s.job(data['id'])
            if job['kind']!='auth' or job['status'] not in ('waiting','running'):raise AppError('This sign-in session is no longer waiting for input.')
            p=s.processes.get(data['id'])
            if not p or p.poll() is not None:raise AppError('Sign-in process has ended.')
            p.stdin.write(str(data.get('value',''))+'\n');p.stdin.flush();return self.send({'sent':True})
        if path=='/api/install':return self.send(s.install(data.get('what')),202)
        if path=='/api/jobs/cancel':return self.send(s.cancel_job(data['id']))
        if path=='/api/generate':return self.send(s.generation(data),202)
        if path=='/api/videos/update':
            v=s.video(data['id'])
            if v.get('status') in ('queued','posted','scheduling_unknown','building','revising'):raise AppError('Wait for the active job or remove this video from the queue before changing its details.')
            v['title']=str(data.get('title',v['title'])).strip()[:180] or v['title'];v['caption']=str(data.get('caption',v.get('caption','')))[:2200]
            if data.get('approve'):
                if not v.get('check',{}).get('pass'):raise AppError('This version has not passed its checks.')
                v['approved']=True
            s.save_video(v);s.persist_run(v);return self.send(s.public_video(v))
        if path=='/api/videos/edit':return self.send(s.ai_edit(data['id'],data),202)
        if path=='/api/videos/element':return self.send(s.direct_edit(data['id'],data),202)
        if path=='/api/videos/clip':return self.send(s.clip_edit(data['id'],data),202)
        if path=='/api/videos/render':return self.send(s.render_existing(data['id']),202)
        if path=='/api/videos/restore':return self.send(s.public_video(s.restore(data['id'],data['version'])))
        if path=='/api/videos/copy':
            original=s.video(data['id']);copy={**original,'id':uid(),'title':original['title']+' (copy)','created':now(),'status':'ready' if original.get('check',{}).get('pass') else 'held','approved':False,'approval_required':True,'cloud_id':None,'scheduled_date':None,'remote_url':None,'permalink':None,'run_path':None,'snapshots':[]}
            if original.get('project'):
                import shutil
                source=s.path(original['project'],True)
                # Keep sibling-relative shared-library and audio-tool imports valid.
                dest=source.with_name(source.name+'-copy-'+copy['id']);shutil.copytree(source,dest,ignore=shutil.ignore_patterns('node_modules','renders','.git','.hyperframes'));copy['project']=str(dest)
            s.save_video(copy);return self.send(s.public_video(copy))
        if path=='/api/cloudinary/connect':
            url=str(data.get('url','')).strip();candidate=cloud.parse_cloud_url(url)
            cloud.cloud_request(s,'GET','ping',credentials=candidate)
            try:old=cloud.cloud_credentials(s)
            except AppError:old=None
            s.save_secrets({'cloudinary_url':url});s.set_setting('connection_check',None)
            if old!=candidate:
                s.settings['make_ready']=False;s.preferences_save();s.set_setting('cloud_sync',None)
                for v in s.videos():
                    if v.get('cloud_id'):v['remote_verified']=False;s.save_video(v)
            return self.send({'connected':True})
        if path=='/api/connections/check':return self.send(s.start_job('sync','Check service connections',lambda jid:cloud.check_connections(s,jid)),202)
        if path=='/api/cloudinary/sync':return self.send(s.start_job('sync','Refresh Cloudinary queue',lambda jid:cloud.sync_cloud(s,jid)),202)
        if path=='/api/schedule':return self.send(s.start_job('queue','Schedule video',lambda jid:cloud.queue_video(s,data['id'],data.get('date') or None,data.get('kind','minimum'),jid),data['id']),202)
        if path=='/api/reschedule':return self.send(s.start_job('queue','Change posting date',lambda jid:cloud.change_queue(s,data['id'],data.get('date')),data['id']),202)
        if path=='/api/unschedule':return self.send(s.start_job('queue','Remove from queue',lambda jid:cloud.change_queue(s,data['id'],cancel=True),data['id']),202)
        if path=='/api/drive/client':
            client=data.get('client',{})
            if not isinstance(client,dict) or 'web' in client:raise AppError('Use a Google Desktop OAuth client JSON file, not a Web client.')
            client=client.get('installed',client)
            if not client.get('client_id') or not str(client['client_id']).endswith('.apps.googleusercontent.com'):raise AppError('Use a Google Desktop OAuth client JSON file.')
            candidate={k:client[k] for k in ('client_id','client_secret') if k in client}
            if candidate!=s.secrets().get('drive_client'):
                s.save_secrets({'drive_client':candidate,'drive_tokens':None});s.set_setting('drive_oauth',None);s.set_setting('connection_check',None)
            return self.send({'saved':True})
        if path=='/api/drive/connect':return self.send(cloud.drive_begin(s,self.server.base))
        if path=='/api/drive/archive':return self.send(s.start_job('archive','Archive video to Drive',lambda jid:cloud.archive(s,data['id'],jid),data['id']),202)
        raise AppError('Action not found.',404)
    def upload(self):
        size=int(self.headers.get('Content-Length','0'))
        if not 0<size<=MAX_UPLOAD:raise AppError('Upload an MP4 up to 100 MB.',413)
        name=Path(urllib.parse.unquote(self.headers.get('X-Filename','video.mp4')).replace('\\','/')).name
        if Path(name).suffix.lower()!='.mp4':raise AppError('Upload MP4 files. Other formats can be converted before upload.')
        folder=self.studio.data/'uploads'/uid();folder.mkdir();path=folder/'video.mp4';remaining=size
        try:
            with path.open('wb') as f:
                while remaining:
                    block=self.rfile.read(min(1024*1024,remaining))
                    if not block:raise AppError('The upload was interrupted.')
                    f.write(block);remaining-=len(block)
            v=self.studio.ingest(path,Path(name).stem);return self.send(self.studio.public_video(v),201)
        except Exception:
            with contextlib.suppress(OSError):path.unlink();folder.rmdir()
            raise

def main():
    parser=argparse.ArgumentParser(description='Run Nokkomo Video Studio on this computer.')
    parser.add_argument('--host',choices=['127.0.0.1','localhost'],default='127.0.0.1');parser.add_argument('--strictPort',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--port',type=int,default=int(os.environ.get('PORT','8765')));parser.add_argument('--workspace',type=Path);parser.add_argument('--data-dir',type=Path);parser.add_argument('--no-open',action='store_true')
    args=parser.parse_args();studio=Studio(args.data_dir,args.workspace)
    try:server=Server(('127.0.0.1',args.port),studio)
    except OSError:
        print(f'Port {args.port} is busy. Close the other Studio window, or use --port 8766.');return 1
    print('\nNokkomo Video Studio\n'+server.base+'\nRuns on this computer. Press Ctrl+C to stop.\n',flush=True)
    if not args.no_open:threading.Timer(.5,lambda:webbrowser.open(server.base)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:
        for id in list(studio.processes):studio.cancel_job(id)
        server.server_close()
    return 0
if __name__=='__main__':sys.exit(main())
