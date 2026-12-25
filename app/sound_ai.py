"""Managed, optional Sound Analyzer neural engines. Never mark installed as verified."""
import json, os, shutil, subprocess, sys, tempfile, time, math
from pathlib import Path
from pip_compat import install_command
import numpy as np
from scipy.io.wavfile import write
import engine_storage as storage

ROOT=Path(__file__).resolve().parent
NAMES=('basic-pitch','crepe')
ADAPTER=1
FLAGS=getattr(subprocess,'CREATE_NO_WINDOW',0)

def folder(root,name):
    if name not in NAMES:raise ValueError('Unknown pitch model')
    return storage.engine_dir(root,name)

def python_path(root,name):return folder(root,name)/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')

def site_path(root,name):
    v=folder(root,name)/'.venv'
    return v/'Lib'/'site-packages' if os.name=='nt' else next(iter((v/'lib').glob('python*/site-packages')),v/'missing')

def weights(root,name):
    s=site_path(root,name)
    return s/('basic_pitch/saved_models/icassp_2022/nmp.onnx' if name=='basic-pitch' else 'torchcrepe/assets/full.pth')

def fingerprint(root,name):
    s=site_path(root,name)
    dependencies=('basic_pitch','onnxruntime') if name=='basic-pitch' else ('torchcrepe','torch','torchaudio')
    files=[python_path(root,name),weights(root,name)]+[s/n/'__init__.py' for n in dependencies]
    if weights(root,name).stat().st_size<10000:raise ValueError('Pitch weights missing or incomplete')
    return [[p.stat().st_size,p.stat().st_mtime_ns] for p in files]

def marker(root,name):return folder(root,name)/'verified.json'

def ready(root,name):
    try:
        v=json.loads(marker(root,name).read_text('utf-8'))
        return v.get('adapter')==ADAPTER and v.get('model')==name and v.get('device')=='cpu' and v.get('fingerprint')==fingerprint(root,name)
    except (OSError,ValueError,TypeError,KeyError):return False

def installed_state(root,name):
    f=folder(root,name);present=f.is_dir() and any(f.iterdir())
    try:fingerprint(root,name);complete=True
    except (OSError,ValueError):complete=False
    try:error=json.loads((f/'verification-result.json').read_text('utf-8')).get('error','')
    except (OSError,ValueError,TypeError):error=''
    is_ready=ready(root,name)
    return {'state':'ready' if is_ready else 'installed' if complete else 'partial' if present else 'missing','files':present,'complete':complete,'expected':1,'weights':int(weights(root,name).is_file()),'diagnostic':{'cpu':error}}

def validate_payload(name,r,duration):
    if r.get('model')!=name or r.get('device')!='cpu':raise ValueError('Unexpected pitch worker result')
    if name=='crepe':
        p=np.asarray([np.nan if v is None else v for v in r['pitch']],dtype=float);q=np.asarray(r['quality'],dtype=float);dt=float(r['dt'])
        if p.ndim!=1 or q.shape!=p.shape or not .005<=dt<=.05 or len(p)>duration/dt+4 or len(p)<max(1,duration/dt-4) or not np.isfinite(q).all() or np.any((q<0)|(q>1)) or np.any(np.isinf(p)) or np.any((p[np.isfinite(p)]<0)|(p[np.isfinite(p)]>127)):raise ValueError('Invalid CREPE track')
        return p,q,dt
    out=[]
    if not isinstance(r.get('events'),list) or len(r['events'])>150000:raise ValueError('Invalid Basic Pitch events')
    for e in r['events']:
        a,b=float(e['start']),float(e['end']);m=int(e['midi']);hz=float(e['hz']);q=float(e['strength'])
        if not all(math.isfinite(v) for v in (a,b,hz,q)) or not 0<=m<=127 or not 0<=q<=1 or hz<=0:raise ValueError('Invalid neural note')
        a=max(0,a);b=min(duration,b)
        if b<=a:continue
        contour=[]
        for t,v in e.get('contour',[]):
            if math.isfinite(t) and math.isfinite(v) and 0<=t<=b-a+.001 and abs(v)<=1200:contour.append([round(t,4),round(v,2)])
        cents=e.get('cents');cents=float(cents) if cents is not None and math.isfinite(cents) else None
        out.append(dict(start=round(a,4),end=round(b,4),midi=m,hz=round(hz,3),cents=cents,strength=q,contour=contour))
    return sorted(out,key=lambda e:(e['start'],e['midi']))

def invoke(root,name,x,sr,progress=lambda _:None,verification=False):
    if not verification and not ready(root,name):raise ValueError('Pitch AI not verified')
    fingerprint(root,name)
    with tempfile.TemporaryDirectory(prefix='cs-pitch-') as d:
        d=Path(d);audio=d/'input.wav';out=d/'result.json';pr=d/'progress.txt'
        # Float PCM preserves the decoded analysis timeline and does not introduce codec delay.
        write(audio,sr,np.asarray(x,dtype=np.float32))
        cmd=[str(python_path(root,name)),str(ROOT/'sound_worker.py'),'--model',name,'--audio',str(audio),'--out',str(out),'--progress',str(pr)]
        env={**os.environ,'PYTHONNOUSERSITE':'1','PYTHONIOENCODING':'utf-8','OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'2','MKL_NUM_THREADS':'4'}
        started=time.monotonic();last=0.
        with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env=env,creationflags=FLAGS) as p:
            while True:
                try:log,_=p.communicate(timeout=3);break
                except subprocess.TimeoutExpired:
                    try:last=max(last,min(1.,float(pr.read_text('ascii'))));progress(last)
                    except (OSError,ValueError):pass
                    if time.monotonic()-started>(180 if verification else 1800):p.kill();p.communicate();raise ValueError('Pitch AI inference timed out')
            if p.returncode or not out.is_file():raise ValueError((log or 'Pitch worker returned no output')[-1400:])
        r=validate_payload(name,json.loads(out.read_text('utf-8')),len(x)/sr);progress(1.);return r

def verify(root,name):
    f=folder(root,name);f.mkdir(parents=True,exist_ok=True);marker(root,name).unlink(missing_ok=True)
    sr=22050;t=np.arange(sr*2)/sr
    # Musical test tone verifies actual inference, not just imports or a checkpoint name.
    x=(.55*np.sin(2*np.pi*220*t)+.15*np.sin(2*np.pi*440*t))*np.minimum(1,t*30)*np.minimum(1,(2-t)*30)
    if name=='basic-pitch':x=.65*x+.23*np.sin(2*np.pi*329.6276*t)
    try:
        print('CS_PROGRESS '+json.dumps({'phase':'verify','file':name,'done':0,'total':0}),flush=True)
        r=invoke(root,name,x.astype('f'),sr,verification=True)
        if name=='crepe':
            p,q,dt=r;valid=np.isfinite(p)&(q>=.35)
            if valid.sum()<10 or abs(float(np.median(p[valid]))-57)>1:raise ValueError('CREPE did not detect the test pitch A3')
        elif not any(abs(e['midi']-57)<=1 and e['end']-e['start']>=.12 for e in r):raise ValueError('Basic Pitch did not detect a test note')
        marker(root,name).write_text(json.dumps({'adapter':ADAPTER,'model':name,'device':'cpu','fingerprint':fingerprint(root,name)}),encoding='utf-8')
        (f/'verification-result.json').write_text('{"error":""}',encoding='utf-8');print(name,'actual inference OK',flush=True)
    except Exception as e:
        (f/'verification-result.json').write_text(json.dumps({'error':str(e)[-1600:]}),encoding='utf-8');raise

def basic_runtime():
    # v0.4.0 uses ONNX by default on Windows with Python < 3.11. Avoid installing TF.
    probe='import sys; assert sys.version_info[:2]==(3,10) and sys.maxsize>2**32'
    def find():
        candidates=[[sys.executable]]
        if os.name=='nt':
            home=Path(os.environ.get('CHORDSTUDIO_HOME',ROOT))
            candidates += [[str(p)] for p in (home/'runtime').glob('3.10*/python/python.exe')]
            for base in (os.environ.get('LOCALAPPDATA'),os.environ.get('ProgramFiles')):
                if base:candidates += [[str(Path(base)/sub/'python.exe')] for sub in ('Programs/Python/Python310','Python310')]
            for manager in ('py','pymanager'):
                if shutil.which(manager):candidates.append([manager,'-3.10'] if manager=='py' else [manager,'exec','-V:3.10'])
        elif shutil.which('python3.10'):candidates.append(['python3.10'])
        for cmd in candidates:
            try:
                if subprocess.run(cmd+['-c',probe],capture_output=True,timeout=30).returncode==0:return cmd
            except (OSError,subprocess.SubprocessError):pass
    cmd=find()
    if cmd:return cmd
    launcher=os.environ.get('CHORDSTUDIO_LAUNCHER')
    if os.name=='nt' and launcher and Path(launcher).is_file():
        if input('Basic Pitch needs private legacy Python 3.10 (end-of-life). Download the pinned standalone runtime? [y/N] ').strip().lower()!='y':raise ValueError('Basic Pitch setup skipped; DSP is available.')
        result=subprocess.run([launcher,'--ensure-pitch-runtime'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=1200)
        if result.returncode:raise ValueError('Private pitch runtime setup failed: '+result.stderr[-1800:])
        cmd=[json.loads(result.stdout)['python']]
        subprocess.run(cmd+['-c',probe],check=True,timeout=30)
        return cmd
    if os.name=='nt' and input('Basic Pitch ONNX needs Python 3.10 x64. Install alongside existing Python via Python Install Manager? [y/N] ').strip().lower()=='y':
        for manager in ('pymanager','py'):
            if shutil.which(manager):
                try:subprocess.run([manager,'install','3.10'],check=True);cmd=find()
                except (OSError,subprocess.SubprocessError):continue
                if cmd:return cmd
    raise ValueError('Install Python 3.10 x64 (py install 3.10), then retry Basic Pitch. Existing runtimes are untouched.')

def setup(root,name):
    from setup_engines import btc_runtime
    f=folder(root,name);f.mkdir(parents=True,exist_ok=True)
    print(('Basic Pitch 0.4.0 / ONNX CPU (Python 3.10; polyphonic)' if name=='basic-pitch' else 'TorchCREPE 0.0.24 / full / CPU (PyTorch; monophonic)')+'. Optional model download. Runtime may require substantial disk space. Separate environment; existing engines are untouched.',flush=True)
    if input('Install and verify this pitch model from official packages? [y/N] ').strip().lower()!='y':return
    if ready(root,name):return
    py=python_path(root,name)
    if not py.is_file():
        v=f/'.venv'
        if v.exists():v.rename(f/('.venv-old-'+str(time.time_ns())))
        subprocess.run((basic_runtime() if name=='basic-pitch' else btc_runtime('CREPE'))+['-m','venv',str(v)],check=True)
    if name=='basic-pitch':
        subprocess.run([str(py),'-c','import sys; assert sys.version_info[:2]==(3,10)'],check=True)
    pip=install_command(str(py))
    if name=='crepe':
        subprocess.run(pip+['torch==2.7.1','torchaudio==2.7.1','--index-url','https://download.pytorch.org/whl/cpu'],check=True)
        subprocess.run(pip+['torchcrepe==0.0.24','numpy>=1.26,<2','librosa>=0.10.2,<0.12','scipy<2'],check=True)
    else:
        subprocess.run(pip+['basic-pitch[onnx]==0.4.0','numpy>=1.26,<2','librosa>=0.10.2,<0.12','onnxruntime>=1.17,<2','scipy<2'],check=True)
    subprocess.run([str(py),'-m','pip','check'],check=True);verify(root,name)
