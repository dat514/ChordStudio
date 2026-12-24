"""ChordStudio local-only HTTP server. Run with Python 3.10+."""
import tempfile
import sound_analyzer as sa
import os, sys, json, re, uuid, time, shutil, threading, traceback, subprocess, mimetypes, hashlib, struct, webbrowser, argparse
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote, parse_qs
from concurrent.futures import ThreadPoolExecutor
from analysis_engine import analyze, ffmpeg, chord_notes, QUAL
from external_engines import capabilities
import desktop_services as ds
import media_tools as mt
from concurrent.futures import ThreadPoolExecutor as CoverPool
COVERS=CoverPool(max_workers=2); COVER_JOBS={}; COVER_LOCK=threading.Lock()
ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get('CHORDSTUDIO_DATA',Path(os.environ.get('CHORDSTUDIO_HOME',ROOT))/'data')).resolve(); DATA.mkdir(parents=True,exist_ok=True)
WEB=ROOT/'web'; POOL=ThreadPoolExecutor(max_workers=1); JOBS={}; LOCK=threading.Lock(); MAX_BYTES=300*1024*1024
SOUND_LOCK=threading.Lock()
EXT={'.mp3','.wav','.flac','.ogg','.m4a','.aac','.mp4','.webm','.opus','.aiff','.wma','.mov','.mkv'}

def atomic(path,obj):
    tmp=path.with_suffix('.'+uuid.uuid4().hex+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False),encoding='utf-8');tmp.replace(path)
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def folder(sid):
    if not re.fullmatch('[a-f0-9]{32}',sid):raise ValueError('Invalid song ID')
    d=DATA/sid
    if not d.is_dir():raise FileNotFoundError('Song not found')
    return d

def meta(d):
    m=load(d/'meta.json');m['cover']=(d/'cover.jpg').is_file();m['video']=(d/'video.mp4').is_file();m['bytes']=mt.sizes(d)['total']
    # Report the model that produced the stored analysis, not the current default.
    # Old libraries may not contain this field in meta.json; read their actual result.
    m['audio']=(d/'audio.mp3').is_file() and not mt.is_link(d/'audio.mp3')
    if m.get('ready') and not m.get('analysisEngine'):
        try:
            result=load(d/'analysis.json');value=result.get('engine')
            if isinstance(value,str) and value.strip():m['analysisEngine']=value
        except (OSError,ValueError,AttributeError):pass
    return m

def cover_request(d,force=False):
    with COVER_LOCK:
        previous=COVER_JOBS.get(d.name)
        if previous and not previous.done():return {'state':'running'}
        if (d/'cover.jpg').exists() and not force:return {'state':'done','cover':True}
        if previous and previous.done() and not force:
            try:r=previous.result();return {'state':'done','cover':(d/'cover.jpg').exists(),**r}
            except Exception as e:return {'state':'error','error':str(e)[:250]}
        COVER_JOBS[d.name]=COVERS.submit(ds.artwork.find,d,meta(d),ds.preferences()['onlineArtwork'],force)
        return {'state':'running'}
def update(j,**kw):
    with LOCK:JOBS[j].update(kw)

def validate_options(o):
    opts={}
    for k,lo,hi in [('bpm',35,250),('offset',0,30),('downbeat',0,5),('meter',3,6),('subdivision',1,2)]:
        if k in o and o[k] is not None:
            v=float(o[k]);
            if not lo<=v<=hi:raise ValueError(k+' out of range')
            opts[k]=int(v) if k in ('downbeat','meter','subdivision') else v
    if o.get('detail') in ('extended','triads'):opts['detail']=o['detail']
    opts['engine']=o.get('engine') if o.get('engine') in ('btc','chordnet') else 'btc'
    if o.get('device') in ('auto','cpu','gpu'):opts['device']=o['device']
    if o.get('rhythm_engine') in ('local','qm'):opts['rhythm_engine']=o['rhythm_engine']
    return opts

def run_job(j,d,opts,download_id=None):
    try:
        update(j,state='running',progress=1,message='Chuẩn bị audio')
        if download_id:
            src,details=mt.download_video(download_id,d,lambda p,m:update(j,progress=p,message=m),ffmpeg());m=meta(d);m.update(details);atomic(d/'meta.json',m)
        else:src=next(d.glob('source.*'))
        if src.suffix.lower() in mt.VIDEO_EXT and not meta(d).get('audioOnly'):
            update(j,progress=26 if download_id else 3,message='Preparing synchronized MP4…')
            video=mt.prepare_video(src,d,ffmpeg())
            if video:src=video
        audio=d/'audio.mp3'
        if not audio.exists() and src.suffix.lower()=='.mp3':
            shutil.copyfile(src,audio)
        if not audio.exists():
            tmp=d/'audio.tmp.mp3'; p=subprocess.run([ffmpeg(),'-nostdin','-v','error','-y','-i',str(src),'-vn','-ac','2','-ar','44100','-t','1801','-codec:a','libmp3lame','-b:a','192k',str(tmp)],capture_output=True,timeout=300,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if p.returncode:raise ValueError('Cannot decode file: '+p.stderr.decode(errors='replace')[-350:])
            tmp.replace(audio)
        result=analyze(src,opts,lambda p,m:update(j,progress=(30+int(p*.69) if download_id else p),message=m));result['songId']=d.name;result['options']=opts
        atomic(d/'analysis.json',result)
        # New analysis starts a new editable track; old edits preserved in backup.
        if (d/'edits.json').exists():(d/'edits.json').replace(d/'edits.previous.json')
        m=meta(d);m.update(duration=result['duration'],bpm=result['bpm'],key=result['key']['name'],analysisEngine=result['engine'],ready=True,updated=time.time());atomic(d/'meta.json',m)
        update(j,state='done',progress=100,message='Hoàn tất')
    except Exception as e:
        traceback.print_exc();update(j,state='error',message=str(e)[:500])

def enqueue(d,opts,download_id=None):
    with LOCK:
        if ds.active():raise ValueError('Engine maintenance is running. Finish it in Settings first.')
        for j,v in JOBS.items():
            if v['songId']==d.name and v['state'] in ('queued','running'):return j
        j=uuid.uuid4().hex;JOBS[j]={'songId':d.name,'state':'queued','progress':0,'message':'Đang chờ'}
    POOL.submit(run_job,j,d,opts,download_id);return j

def varlen(n):
    n=max(0,int(n));a=[n&127];n>>=7
    while n:a.append((n&127)|128);n>>=7
    return bytes(a[::-1])

def midi_file(cells,bpm,transpose=0,bass=True,quantize=False,offset=0,subdivision=1):
    ppq=480; us=round(60e6/bpm)
    def track(events):
        b=bytearray();prev=0
        for t,_,data in sorted(events,key=lambda x:(x[0],x[1])):
            b.extend(varlen(t-prev));b.extend(data);prev=t
        b.extend(b'\x00\xff\x2f\x00');return b'MTrk'+struct.pack('>I',len(b))+b
    def named(name):return b'\xff\x03'+varlen(len(name))+name.encode('ascii')
    tempo=track([(0,0,named('Tempo')),(0,1,b'\xff\x51\x03'+us.to_bytes(3,'big'))])
    tr=[[(0,0,named('Chords')),(0,1,b'\xc0\x00')],[(0,0,named('Bass')),(0,1,b'\xc1\x21')]]
    # Merge repeated cells to sustained notes, preserving timing and explicit chord changes.
    merged=[]
    for c in cells:
        if merged and merged[-1]['chord']==c['chord'] and abs(merged[-1]['end']-c['start'])<.01:merged[-1]['end']=c['end']
        else:merged.append(dict(c))
    def tick(t):
        v=(t-offset if quantize else t)*bpm/60*ppq
        return max(0,round(v/(ppq/subdivision))*int(ppq/subdivision) if quantize else round(v))
    for c in merged:
        notes,root=chord_notes(c['chord']);a,z=tick(c['start']),tick(c['end']);z=max(a+1,z)
        if not notes:continue
        base=60+(notes[0]+transpose)%12
        quality=re.fullmatch(r'[A-G][#b]?([^/]*)(?:/[A-G][#b]?)?',c['chord'])[1].replace(':','')
        quality={'maj':'','min':'m','min7':'m7','M7':'maj7','hdim7':'m7b5'}.get(quality,quality)
        pitches=[base+interval for interval in QUAL[quality]]
        for k in pitches:tr[0].extend([(a,3,bytes([0x90,k,78])),(z,2,bytes([0x80,k,0]))])
        if bass:
            k=36+(root+transpose)%12;tr[1].extend([(a,3,bytes([0x91,k,87])),(z,2,bytes([0x81,k,0]))])
    tracks=[tempo,track(tr[0])]+([track(tr[1])] if bass else [])
    return b'MThd'+struct.pack('>IHHH',6,1,len(tracks),ppq)+b''.join(tracks)

class Handler(BaseHTTPRequestHandler):
    server_version='ChordStudio/2.0'
    def log_message(self,format,*args):print(format%args,flush=True)
    def send_json(self,obj,status=200):self.send_bytes(json.dumps(obj,ensure_ascii=False,allow_nan=False).encode(),'application/json; charset=utf-8',status)
    def send_bytes(self,data,typ,status=200,extra=None):
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(data)));self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store')
        for k,v in (extra or {}).items():self.send_header(k,v)
        self.end_headers()
        try:self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError):pass
    def safe_host(self):
        h=self.headers.get('Host','').split(':')[0];return h in ('127.0.0.1','localhost')
    def read_json(self):
        n=int(self.headers.get('Content-Length','0'))
        if n<0 or n>4*1024*1024:raise ValueError('Invalid JSON size')
        return json.loads(self.rfile.read(n) or b'{}')
    def do_GET(self):
        try:
            if not self.safe_host():return self.send_json({'error':'Local access only'},403)
            p=urlparse(self.path).path;seg=p.strip('/').split('/')
            if p=='/api/library':
                a=[]
                for d in DATA.iterdir():
                    if d.is_dir() and (d/'meta.json').exists():
                        try:a.append(meta(d))
                        except (ValueError,OSError):pass
                return self.send_json(sorted(a,key=lambda m:m.get('updated',0),reverse=True))
            if p=='/api/capabilities':return self.send_json(capabilities())
            if p=='/api/desktop/model-usage':return self.send_json(ds.engine_storage.model_usage(ds.external_engines.ENGINES))
            if p=='/api/youtube/status':return self.send_json({'ready':mt.ready()})
            if p=='/api/storage/media':
                rows=[]
                for d in DATA.iterdir():
                    if not re.fullmatch('[a-f0-9]{32}',d.name) or not (d/'meta.json').is_file() or mt.is_link(d):continue
                    try:rows.append({'id':d.name,'name':meta(d)['name'],'updated':meta(d).get('updated',0),**mt.sizes(d)})
                    except (OSError,ValueError,KeyError):continue
                return self.send_json({'songs':sorted(rows,key=lambda x:x['updated']),'total':sum(x['total'] for x in rows)})
            if p=='/api/desktop/status':return self.send_json(ds.status())
            if p=='/api/desktop/release':return self.send_json(ds.updater.check())
            if p=='/api/desktop/task':return self.send_json(ds.task_status())
            if p=='/api/desktop/log':
                f=ds.LOGS/'maintenance.log';g=ds.LOGS/'desktop.log';lines=[]
                for f in (f,g,ds.LOGS/'launcher.log'):
                    if f.exists():
                        with f.open('rb') as lf:
                            lf.seek(max(0,f.stat().st_size-30000));lines.append(f.name+'\n'+lf.read().decode('utf-8','replace'))
                return self.send_json({'log':'\n\n'.join(lines)})
            if len(seg)==3 and seg[:2]==['api','cover']:
                f=folder(seg[2])/'cover.jpg'
                if not f.is_file():return self.send_json({'error':'No cover'},404)
                return self.send_bytes(f.read_bytes(),'image/jpeg')
            if len(seg)==3 and seg[:2]==['api','jobs']:
                with LOCK:v=JOBS.get(seg[2],{}).copy()
                return self.send_json(v,200 if v else 404)
            if len(seg)==3 and seg[:2]==['api','song']:
                d=folder(seg[2]);r=load(d/'analysis.json');return self.send_json({'meta':meta(d),'analysis':r,'edits':load(d/'edits.json') if (d/'edits.json').exists() else {}})
            if len(seg)==3 and seg[:2]==['api','media']:return self.serve_media(folder(seg[2])/'audio.mp3')
            if len(seg)==3 and seg[:2]==['api','video']:return self.serve_media(folder(seg[2])/'video.mp4','video/mp4')
            if p.startswith('/api/'):return self.send_json({'error':'Not found'},404)
            f=WEB/('index.html' if p=='/' else unquote(p).lstrip('/')); f=f.resolve()
            if WEB.resolve() not in f.parents or not f.is_file():return self.send_json({'error':'Not found'},404)
            return self.send_bytes(f.read_bytes(),mimetypes.guess_type(f.name)[0] or 'application/octet-stream')
        except FileNotFoundError:return self.send_json({'error':'Not found'},404)
        except Exception as e:return self.send_json({'error':str(e)},400)
    def serve_media(self,path,typ='audio/mpeg'):
        size=path.stat().st_size;a=0;b=size-1;status=200
        rg=self.headers.get('Range')
        if rg:
            m=re.fullmatch(r'bytes=(\d+)-(\d*)',rg)
            if not m:return self.send_bytes(b'',typ,416,{'Content-Range':f'bytes */{size}'})
            a=int(m[1]);b=min(size-1,int(m[2])) if m[2] else size-1
            if a>b or a>=size:return self.send_bytes(b'',typ,416,{'Content-Range':f'bytes */{size}'})
            status=206
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(b-a+1))
        if status==206:self.send_header('Content-Range',f'bytes {a}-{b}/{size}')
        self.end_headers()
        try:
            with path.open('rb') as f:
                f.seek(a);left=b-a+1
                while left:
                    z=f.read(min(left,128*1024))
                    if not z:break
                    self.wfile.write(z);left-=len(z)
        except (BrokenPipeError,ConnectionResetError):pass
    def do_POST(self):
        try:
            origin=self.headers.get('Origin','');host=self.headers.get('Host','')
            if not self.safe_host() or self.headers.get('X-ChordStudio')!='1' or (origin and origin!='http://'+host):return self.send_json({'error':'Local requests only'},403)
            p=urlparse(self.path).path
            if p=='/api/sound/analyze':
                name=Path(unquote(self.headers.get('X-Filename','sample.wav')).replace('\\','/')).name
                ext=Path(name).suffix.lower();n=int(self.headers.get('Content-Length','0'));mode=self.headers.get('X-Sound-Mode','auto')
                if ext not in EXT or not 0<n<=sa.MAX_UPLOAD or mode not in ('mono','poly','auto'):raise ValueError('Unsupported sample, invalid mode or exceeds 64 MB.')
                if not SOUND_LOCK.acquire(blocking=False):return self.send_json({'error':'Sound analysis already running.'},409)
                try:
                    with tempfile.TemporaryDirectory(prefix='chordstudio-sound-') as td:
                        src=Path(td)/('sample'+ext)
                        with src.open('wb') as f:
                            remaining=n
                            while remaining:
                                z=self.rfile.read(min(remaining,1024*1024))
                                if not z:raise ValueError('Incomplete upload')
                                f.write(z);remaining-=len(z)
                        result=sa.analyze_sample(src,mode)
                    return self.send_json(result)
                finally:SOUND_LOCK.release()
            if p=='/api/upload':
                name=Path(unquote(self.headers.get('X-Filename','song.mp3')).replace('\\','/')).name[:180];ext=Path(name).suffix.lower();n=int(self.headers.get('Content-Length','0'))
                if ext not in EXT or not 0<n<=MAX_BYTES:raise ValueError('Unsupported file or exceeds 300 MB.')
                sid=uuid.uuid4().hex;d=DATA/sid;d.mkdir();h=hashlib.sha256()
                try:
                    with (d/('source'+ext)).open('wb') as f:
                        remaining=n
                        while remaining:
                            z=self.rfile.read(min(remaining,1024*1024))
                            if not z:raise ValueError('Incomplete upload')
                            h.update(z);f.write(z);remaining-=len(z)
                    atomic(d/'meta.json',{'id':sid,'name':Path(name).stem,'filename':name,'sha256':h.hexdigest(),'ready':False,'updated':time.time()});opts=validate_options(json.loads(unquote(self.headers.get('X-Options','%7B%7D'))));j=enqueue(d,opts)
                except Exception:shutil.rmtree(d,ignore_errors=True);raise
                return self.send_json({'songId':sid,'jobId':j},202)
            obj=self.read_json()
            if p=='/api/youtube/search':return self.send_json({'results':mt.search(obj.get('query'),obj.get('limit',20))})
            if p=='/api/youtube/import':
                if obj.get('authorized') is not True:raise ValueError('Confirm permission to download this video.')
                vid=str(obj.get('id',''));mt.url_for(vid)
                if not mt.ready():raise ValueError('Install the YouTube helper first.')
                sid=uuid.uuid4().hex;d=DATA/sid;d.mkdir()
                try:
                    atomic(d/'meta.json',{'id':sid,'name':vid,'filename':vid+'.mp4','youtube':vid,'ready':False,'updated':time.time()})
                    j=enqueue(d,validate_options(obj.get('options',{})),vid)
                except Exception:shutil.rmtree(d,ignore_errors=True);raise
                return self.send_json({'songId':sid,'jobId':j},202)
            if p=='/api/storage/cleanup':
                if obj.get('confirmed') is not True:raise ValueError('Confirmation required')
                ids=obj.get('ids');mode=obj.get('mode')
                if not isinstance(ids,list) or not 1<=len(ids)<=1000:raise ValueError('Select songs first')
                with LOCK,COVER_LOCK:
                    if ds.active() or any(v['state'] in ('queued','running') for v in JOBS.values()) or any(not COVER_JOBS[k].done() for k in ids if k in COVER_JOBS):raise ValueError('Wait for active analysis, downloads and cover searches to finish.')
                    for sid in ids:mt.owned_folder(DATA,sid)
                    for sid in ids:mt.remove_song(DATA,sid,mode);COVER_JOBS.pop(sid,None)
                return self.send_json({'ok':True})
            if p=='/api/storage/export-mp3':
                if obj.get('confirmed') is not True:raise ValueError('Confirmation required')
                d=mt.owned_folder(DATA,obj.get('songId',''));return self.send_json({'path':mt.export_audio(d,obj.get('path',''),meta(d)['name'],DATA)})
            if p=='/api/desktop/preferences':return self.send_json(ds.configure(obj))
            if p=='/api/desktop/storage':
                if obj.get('action')=='choose' and (ds.active() or any(v['state'] in ('queued','running') for v in list(JOBS.values()))):raise ValueError('Wait for current tasks to finish')
                return self.send_json(ds.storage_action(obj.get('action')))
            if p=='/api/desktop/engine-location':
                if obj.get('action') in ('new','reuse'):
                    with LOCK:
                        if ds.active() or any(v['state'] in ('queued','running') for v in JOBS.values()):raise ValueError('Wait for current tasks to finish')
                        return self.send_json(ds.engine_location(obj))
                return self.send_json(ds.engine_location(obj))
            if p=='/api/desktop/action':
                action=obj.get('action');engine=obj.get('engine')
                if action=='delete' and obj.get('confirmed') is not True:raise ValueError('Confirmation required')
                with LOCK:
                    if any(v['state'] in ('queued','running') for v in JOBS.values()):raise ValueError('Wait for analysis to finish')
                    return self.send_json(ds.launch(action,engine),202)
            if p=='/api/desktop/quit':
                if obj.get('confirmed') is not True:raise ValueError('Confirmation required')
                with LOCK:
                    if ds.active() or any(v['state'] in ('queued','running') for v in JOBS.values()):raise ValueError('Wait for current tasks to finish')
                    self.send_json({'ok':True})
                    threading.Thread(target=self.server.shutdown,daemon=True).start()
                return
            if p=='/api/desktop/input':return self.send_json(ds.send_input(obj.get('id'),obj.get('value')))
            d=folder(obj.get('songId',''))
            if p=='/api/cover/find':return self.send_json(cover_request(d,bool(obj.get('force'))))
            if p=='/api/analyze':return self.send_json({'jobId':enqueue(d,validate_options(obj.get('options',{})))},202)
            if p=='/api/edit':
                analysis=load(d/'analysis.json');edits={}
                for k,v in obj.get('edits',{}).items():
                    i=int(k)
                    if not 0<=i<len(analysis['cells']):raise ValueError('Invalid beat')
                    chord_notes(str(v));edits[str(i)]=str(v)
                atomic(d/'edits.json',edits);return self.send_json({'ok':True})
            if p=='/api/export/midi':
                a=load(d/'analysis.json');cells=[dict(c) for c in a['cells']];edits=obj.get('edits',{})
                for k,v in edits.items():
                    i=int(k);chord_notes(v)
                    if not 0<=i<len(cells):raise ValueError('Invalid beat')
                    cells[i]['chord']=v
                transpose=int(obj.get('transpose',0));
                if not -24<=transpose<=24:raise ValueError('Invalid transpose')
                if obj.get('simplify'):
                    for c in cells:
                        lab=c['chord']
                        if lab!='N':c['chord']=re.match(r'^[A-G][#b]?',lab)[0]+('m' if re.match(r'^[A-G][#b]?(?:m(?!aj)|dim)',lab) else '')
                data=midi_file(cells,a['bpm'],transpose,bool(obj.get('bass',True)),bool(obj.get('quantize',False)),a['offset'],a['subdivision']);return self.send_bytes(data,'audio/midi',extra={'Content-Disposition':'attachment; filename="chords.mid"'})
            return self.send_json({'error':'Not found'},404)
        except FileNotFoundError:return self.send_json({'error':'Song not found'},404)
        except Exception as e:return self.send_json({'error':str(e)[:500]},400)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--port',type=int,default=8765);ap.add_argument('--no-browser',action='store_true');args=ap.parse_args()
    httpd=ThreadingHTTPServer(('127.0.0.1',args.port),Handler);url=f'http://127.0.0.1:{args.port}';print('ChordStudio: '+url,flush=True)
    if not args.no_browser:threading.Timer(.5,lambda:webbrowser.open(url)).start()
    try:httpd.serve_forever()
    except KeyboardInterrupt:pass
    finally:httpd.server_close()
if __name__=='__main__':main()
