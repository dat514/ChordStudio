"""Managed Beat This final0 and optional CASM. Verification is per decoder/device."""
import hashlib, json, os, math, subprocess, sys, tempfile, time, urllib.request, re
from pathlib import Path
from pip_compat import install_command
import numpy as np
import engine_storage as storage
ROOT=Path(__file__).resolve().parent
WEIGHT_URL='https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/final0.ckpt'
CASM_REPO='https://github.com/zhanh-he/casm-beat-tracking'
ADAPTER=2
MODES=('beat','casm')

def base(root):return storage.engine_dir(root,'beat-this')
def checkpoint(root):return base(root)/'weights'/'final0.ckpt'
def python_path(root):return base(root)/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
def marker(root):return base(root)/'verified.json'
def valid_weight(root):
    try:
        p=checkpoint(root)
        with p.open('rb') as f:return 60_000_000<p.stat().st_size<120_000_000 and f.read(4)==b'PK\x03\x04'
    except OSError:return False

def site_path(root):
    p=base(root)/'.venv'
    return p/'Lib'/'site-packages' if os.name=='nt' else next(iter((p/'lib').glob('python*/site-packages')),p/'missing')

def fingerprint(root):
    p=checkpoint(root);py=python_path(root);site=site_path(root)
    # Reject stale verification if a package or runtime was replaced/deleted.
    entries=[p,py]+[site/n/'__init__.py' for n in ('torch','torchaudio','beat_this')]
    return [[x.stat().st_size,x.stat().st_mtime_ns] for x in entries]

def casm_fingerprint(root):
    p=site_path(root)/'casm_beat_tracking'/'__init__.py'
    return [p.stat().st_size,p.stat().st_mtime_ns]

def verified(root):
    try:
        v=json.loads(marker(root).read_text('utf-8'))
        if v.get('adapter')==ADAPTER and valid_weight(root) and v.get('fingerprint')==fingerprint(root):return v
    except (ValueError,OSError,TypeError):pass
    return {}

def devices(root,mode):
    v=verified(root)
    if mode=='casm':
        try:
            if v.get('casmFingerprint')!=casm_fingerprint(root):return []
        except OSError:return []
    return [d for d in v.get('devices',{}).get(mode,[]) if d in ('cpu','gpu')]
def ready(root,mode):return bool(devices(root,mode))

def installed_state(root):
    p=base(root);v=verified(root);files=p.is_dir() and any(p.iterdir());py=python_path(root);w=valid_weight(root)
    site=site_path(root)
    complete=w and py.is_file() and (site/'torch').is_dir() and (site/'beat_this').is_dir()
    try:errors=json.loads((p/'verification-result.json').read_text('utf-8')).get('errors',{})
    except (OSError,ValueError):errors={}
    return {'state':'ready' if ready(root,'beat') else 'installed' if complete else 'partial' if files else 'missing','files':bool(files),'complete':bool(complete or ready(root,'beat')),'expected':1,'weights':int(w),'diagnostic':{'cpu':errors.get('beat:cpu','')},'casmReady':ready(root,'casm'),'casmDiagnostic':errors.get('casm:cpu',''),'casmDevices':devices(root,'casm')}

def phase(name,file,**extra):print('CS_PROGRESS '+json.dumps({'phase':name,'file':file,'done':0,'total':0,**extra}),flush=True)

def validate(result,duration):
    beats=np.asarray(result['beats'],dtype=float);downs=np.asarray(result['downbeats'],dtype=float)
    if beats.ndim!=1 or downs.ndim!=1 or not np.isfinite(beats).all() or not np.isfinite(downs).all():raise ValueError('Invalid beat output')
    if np.any(np.diff(beats)<=0) or np.any(np.diff(downs)<=0):raise ValueError('Unsorted beat output')
    beats=beats[(beats>=0)&(beats<duration)];downs=downs[(downs>=0)&(downs<duration)]
    if len(beats)<2:raise ValueError('Too few detected beats')
    bpm=float(60/np.median(np.diff(beats)))
    if not 25<=bpm<=350:raise ValueError('Implausible detected tempo')
    indices=[]
    for t in downs:
        i=int(np.argmin(np.abs(beats-t)))
        if abs(beats[i]-t)<=.075:indices.append(i)
    return bpm,beats,sorted(set(indices))

def invoke(root,audio,mode,device,duration,heartbeat=False):
    if mode not in MODES or device not in ('cpu','gpu'):raise ValueError('Invalid rhythm configuration')
    if not valid_weight(root) or not python_path(root).is_file():raise ValueError('Missing Beat This files')
    with tempfile.TemporaryDirectory(prefix='cs-beat-') as d:
        out=Path(d)/'result.json';cmd=[str(python_path(root)),str(ROOT/'beat_worker.py'),'--audio',str(Path(audio).resolve()),'--checkpoint',str(checkpoint(root).resolve()),'--out',str(out),'--decoder',mode,'--device',device]
        env={**os.environ,'PYTHONNOUSERSITE':'1','PYTHONIOENCODING':'utf-8','TORCH_FORCE_WEIGHTS_ONLY_LOAD':'1'}
        start=time.monotonic()
        with subprocess.Popen(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as p:
            while True:
                try:stdout,stderr=p.communicate(timeout=8 if heartbeat else 60);break
                except subprocess.TimeoutExpired:
                    elapsed=int(time.monotonic()-start)
                    if heartbeat:phase('verify','Beat This / '+mode+' / '+device,elapsed=elapsed)
                    if elapsed>= (600 if heartbeat else 1800):p.kill();p.communicate();raise ValueError('Beat inference timed out')
            if p.returncode or not out.is_file():raise ValueError((stderr or stdout or 'No output')[-1500:])
        r=json.loads(out.read_text('utf-8'))
        if r.get('decoder')!=mode or r.get('device') not in (('cpu',) if device=='cpu' else ('cuda','rocm')):raise ValueError('Unverified decoder/device result')
        return (*validate(r,duration),r['device'])

def track(root,audio,mode,duration):
    choices=devices(root,mode)
    if not choices:raise ValueError('Beat This '+mode+' not verified. Install in Settings.')
    # Auto independently picks a verified rhythm GPU (BTC can still run CPU).
    device='gpu' if 'gpu' in choices else 'cpu'
    try:return invoke(root,audio,mode,device,duration)
    except Exception:
        if device=='gpu' and 'cpu' in choices:return invoke(root,audio,mode,'cpu',duration)
        raise

def verify(root):
    from scipy.io.wavfile import write
    folder=base(root);folder.mkdir(parents=True,exist_ok=True);marker(root).unlink(missing_ok=True)
    if not valid_weight(root) or not python_path(root).is_file():raise ValueError('Install Beat This first')
    # Musical synthetic smoke audio, not a benchmark of recognition quality.
    sr=22050;duration=16.;x=np.zeros(int(sr*duration),np.float32);t=np.arange(int(sr*.18))/sr
    for i in range(32):
        a=int(i*.5*sr);z=.45*np.sin(2*np.pi*(150 if i%4==0 else 900)*t)*np.exp(-t*25)
        x[a:a+len(z)]+=z
        n=np.arange(int(sr*.40))/sr
        x[a:a+len(n)]+=.14*sum(np.sin(2*np.pi*f*n) for f in (130.81,164.81,196))*np.exp(-n*6)
    tested={};errors={}
    with tempfile.TemporaryDirectory(prefix='cs-beat-verify-') as d:
        audio=Path(d)/'smoke.wav';write(audio,sr,(np.clip(x,-1,1)*32767).astype('int16'))
        # Avoid repeated GPU failures on CPU-only installs.
        probe=subprocess.run([str(python_path(root)),'-c','import torch; print(int(torch.cuda.is_available()))'],capture_output=True,text=True,timeout=60,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        available=['cpu','gpu'] if probe.returncode==0 and probe.stdout.strip().endswith('1') else ['cpu']
        for mode in MODES:
            for device in available:
                try:
                    phase('verify','Beat This / '+mode+' / '+device)
                    bpm,beats,downs,_=invoke(root,audio,mode,device,duration,True)
                    if len(beats)<4 or not downs:raise ValueError('Smoke audio did not produce usable beats and downbeats')
                    tested.setdefault(mode,[]).append(device);print(mode,device,'inference OK; BPM',round(bpm,1),flush=True)
                except Exception as e:errors[mode+':'+device]=str(e)[-1200:];print(mode,device,'not verified:',errors[mode+':'+device],flush=True)
    (folder/'verification-result.json').write_text(json.dumps({'errors':errors},ensure_ascii=False),encoding='utf-8')
    if not tested.get('beat'):raise ValueError('Beat This failed actual inference; see log')
    marker(root).write_text(json.dumps({'adapter':ADAPTER,'fingerprint':fingerprint(root),'devices':tested,'casmFingerprint':casm_fingerprint(root) if tested.get('casm') else None}),encoding='utf-8')
    return tested

def setup(root):
    from setup_engines import download,btc_runtime
    folder=base(root);folder.mkdir(parents=True,exist_ok=True)
    print('Beat This! final0 (MIT; ~78 MB weights). CPU runtime may take >1 GB. Official CASM is experimental. Existing chord model Python environments are not modified.',flush=True)
    if input('Download/install Beat This and optional CASM? [y/N] ').strip().lower()!='y':return
    if ready(root,'beat') and ready(root,'casm'):print('Already verified.');return
    # Reuse existing local files. No destructive reinstall of another model's venv.
    p=checkpoint(root)
    if not valid_weight(root):
        if p.exists():p.rename(p.with_suffix('.invalid-'+str(time.time_ns())))
        download(WEIGHT_URL,p)
        if not valid_weight(root):raise ValueError('Invalid checkpoint. Check official source/download.')
    py=python_path(root)
    if not py.is_file():
        phase('prepare','Beat This Python environment');subprocess.run(btc_runtime('Beat This')+['-m','venv',str(folder/'.venv')],check=True)
    pip=install_command(str(py))
    def run(*args):subprocess.run(pip+list(args),check=True)
    # Preserve an already working matching torch/torchaudio runtime, including GPU.
    probe=subprocess.run([str(py),'-c','import torch, torchaudio; assert torch.__version__.split("+")[0]==torchaudio.__version__.split("+")[0]'],capture_output=True,timeout=90,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if probe.returncode:
        phase('prepare','PyTorch CPU + torchaudio');run('torch==2.7.1','torchaudio==2.7.1','--index-url','https://download.pytorch.org/whl/cpu')
    phase('prepare','Beat This dependencies');run('beat-this==1.1.0','numpy<3','scipy','tqdm','einops','soxr','rotary-embedding-torch')
    # Install CASM from an immutable upstream commit; reuse cached archive on repair.
    try:
        phase('prepare','CASM source')
        downloads=folder/'downloads';downloads.mkdir(exist_ok=True);archives=sorted(downloads.glob('casm-*.zip'))
        if archives:z=archives[-1]
        else:
            req=urllib.request.Request('https://api.github.com/repos/zhanh-he/casm-beat-tracking/commits/main',headers={'User-Agent':'ChordStudio setup','Accept':'application/vnd.github+json'})
            with urllib.request.urlopen(req,timeout=45) as response:sha=json.load(response)['sha']
            if not re.fullmatch('[a-f0-9]{40}',sha):raise ValueError('CASM commit unavailable')
            z=download(CASM_REPO+'/archive/'+sha+'.zip',downloads/('casm-'+sha+'.zip'))
        run(str(z))
    except Exception as e:print('CASM optional setup failed; verifying Beat This independently:',e,flush=True)
    verified_modes=verify(root)
    if 'casm' not in verified_modes:print('Beat This ready; CASM not verified. Use Beat This alone or repair in Settings.',flush=True)
