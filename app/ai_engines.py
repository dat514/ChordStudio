"""Optional model adapters. No implicit model download, no silent AI fallback."""
import json, math, os, subprocess, sys, tempfile, time, shutil, urllib.parse, urllib.error
from pathlib import Path
from pip_compat import install_command
from engine_storage import engine_dir

ROOT = Path(__file__).resolve().parent
NAMES = {'btc':'BTC','chordnet':'ChordNet','lv-chordia':'LV-Chordia'}
DEVICES = ('auto','cpu','gpu')

def python_path(root, engine):
    return engine_dir(root,engine)/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')

def source_path(root,engine='chordnet'):
    return engine_dir(root,engine)/'source'

def site_packages(root,engine):
    venv=engine_dir(root,engine)/'.venv'
    return venv/'Lib'/'site-packages' if os.name=='nt' else next(iter((venv/'lib').glob('python*/site-packages')),venv/'missing')

def checkpoint_files(root,engine='chordnet'):
    if engine=='lv-chordia':
        folder=engine_dir(root,engine)/'.venv'/'share'/'lv-chordia'/'cache_data'
        return [folder/f'joint_chord_net_ismir_naive_v1.0_reweight(0.0,10.0)_s{i}.best.sdict' for i in range(5)]
    src=source_path(root,engine)
    if engine!='chordnet':raise ValueError('Unsupported AI adapter')
    return [src/'checkpoints'/'2e1d_model_best.pth']

def ready(root, engine):
    if engine not in ('chordnet','lv-chordia'):return False
    try:
        p=engine_dir(root,engine)/'verified.json'; info=json.loads(p.read_text('utf-8'))
        if not python_path(root,engine).is_file() or info.get('engine')!=engine or info.get('verified') is not True or info.get('adapter')!=2:return False
        if not source_complete(root,engine) or not all(valid_weight(f) for f in checkpoint_files(root,engine)):return False
        if info.get('weights')!=[[f.stat().st_size,f.stat().st_mtime_ns] for f in checkpoint_files(root,engine)]:return False
        return True
    except (OSError,ValueError,TypeError):return False

def source_complete(root,engine):
    if engine=='lv-chordia':
        site=site_packages(root,engine)
        return (site/'lv_chordia'/'chord_recognition.py').is_file() and (site/'lv_chordia'/'data'/'submission_chord_list.txt').is_file()
    src=source_path(root,engine)
    names=('src/evaluation/test.py','config/ChordMini.yaml','requirements.txt')
    return all((src/n).is_file() for n in names)

def installed_state(root,engine):
    folder=engine_dir(root,engine);py=python_path(root,engine)
    try:files=folder.is_dir() and any(folder.iterdir())
    except OSError:files=False
    paths=checkpoint_files(root,engine);weights=sum(valid_weight(f) for f in paths)
    site=folder/'.venv'/'Lib'/'site-packages' if os.name=='nt' else next(iter((folder/'.venv'/'lib').glob('python*/site-packages')),folder/'.venv'/'missing')
    complete=py.is_file() and source_complete(root,engine) and weights==len(paths) and all((site/n).is_dir() for n in ('torch','librosa'))
    state='ready' if ready(root,engine) else 'installed' if complete else 'partial' if files else 'missing'
    try:diagnostic=json.loads((folder/'verification-result.json').read_text('utf-8')).get('errors',{})
    except (OSError,ValueError):diagnostic={}
    return {'state':state,'files':bool(files),'complete':bool(complete),'weights':weights,'expected':len(checkpoint_files(root,engine)),'diagnostic':diagnostic}

def devices(root,engine):
    if not ready(root,engine):return []
    try:return json.loads((engine_dir(root,engine)/'verified.json').read_text('utf-8')).get('devices',[])
    except (OSError,ValueError):return []

def invoke(root,engine,audio,out,device='auto',heartbeat=False):
    if device not in DEVICES:raise ValueError('Invalid AI device')
    py=python_path(root,engine)
    if not py.is_file():raise ValueError('Missing model Python environment')
    env=os.environ.copy();env['PYTHONIOENCODING']='utf-8';env['PYTHONNOUSERSITE']='1'
    # FFmpeg bundled by the app can be used by dependencies via its actual path.
    from analysis_engine import ffmpeg
    env['PATH']=str(Path(ffmpeg()).parent)+os.pathsep+env.get('PATH','')
    cmd=[str(py),str(ROOT/'ai_worker.py'),'--engine',engine,'--audio',str(Path(audio).resolve()),'--out',str(Path(out).resolve()),'--device',device,'--source',str(source_path(root,engine).resolve())]
    if heartbeat:
        start=time.monotonic();limit=900
        with subprocess.Popen(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8',errors='replace',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as p:
            while True:
                try:stdout,stderr=p.communicate(timeout=8);break
                except subprocess.TimeoutExpired:
                    elapsed=int(time.monotonic()-start);phase('verify',NAMES[engine]+' / '+device.upper(),elapsed=elapsed)
                    if elapsed>=limit:
                        p.kill();p.communicate();raise ValueError('Inference timed out after 15 minutes; check model logs and hardware.')
            code=p.returncode
    else:
        p=subprocess.run(cmd,env=env,capture_output=True,encoding='utf-8',errors='replace',timeout=1800,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));code,stdout,stderr=p.returncode,p.stdout,p.stderr
    if code or not Path(out).is_file():raise ValueError(NAMES[engine]+' failed: '+(stderr or stdout)[-1700:])
    result=json.loads(Path(out).read_text('utf-8'))
    if not result.get('rows') or result.get('device') not in ('cpu','cuda','rocm'):raise ValueError('Invalid model result')
    return result

def segments(root,engine,path,duration,triads=False,device='auto'):
    if not ready(root,engine):raise ValueError(NAMES[engine]+' is not verified. Open Settings to install or verify it first.')
    if device=='gpu' and 'gpu' not in devices(root,engine):raise ValueError('GPU is not verified for this model. Select CPU/Auto or verify your GPU environment.')
    if device=='auto':device='gpu' if 'gpu' in devices(root,engine) else 'cpu'
    if device=='cpu' and 'cpu' not in devices(root,engine):raise ValueError('CPU is not verified for this model.')
    from external_engines import normalize_label
    from analysis_engine import chord_notes
    with tempfile.TemporaryDirectory(prefix='chordstudio-ai-') as td:
        result=invoke(root,engine,path,Path(td)/'result.json',device)
    rows=[];unsupported=[]
    for s,e,l in result['rows']:
        s,e=float(s),float(e)
        if not math.isfinite(s) or not math.isfinite(e):continue
        s,e=max(0,s),min(duration,e)
        if e<=s:continue
        try:label=normalize_label(l,triads);chord_notes(label)
        except ValueError:unsupported.append(str(l));continue
        rows.append((s,e,label))
    if not rows:raise ValueError('Model returned no supported chord labels')
    return rows,unsupported,result['device']

def verify(root,engine):
    """Run actual audio inference on CPU and optionally GPU before marking ready."""
    import numpy as np
    from scipy.io.wavfile import write
    folder=engine_dir(root,engine);folder.mkdir(parents=True,exist_ok=True)
    marker=folder/'verified.json';marker.unlink(missing_ok=True)
    if engine not in ('chordnet','lv-chordia'):raise ValueError('Unsupported AI adapter')
    if not source_complete(root,engine) or any(not valid_weight(f) for f in checkpoint_files(root,engine)):
        raise ValueError(NAMES[engine]+' needs complete official source and checkpoints. Install missing files first.')
    tested=[];hardware={};quality={};errors={}
    phase('verify',NAMES[engine])
    with tempfile.TemporaryDirectory(prefix='chordstudio-model-test-') as td:
        audio=Path(td)/'test.wav';t=np.arange(44100*4)/44100
        parts=[]
        for notes in ((48,60,64,67),(45,57,60,64),(41,53,57,60),(43,55,59,62)):
            x=np.zeros_like(t)
            for i,n in enumerate(notes):
                f=440*2**((n-69)/12);delay=i*.035;u=np.maximum(t-delay,0)
                env=(t>=delay)*np.minimum(u/.015,1)*(.25+.75*np.exp(-u/1.3))*np.minimum((4-t)/.08,1)
                x+=env*sum(np.sin(2*np.pi*f*h*u)/h**1.6 for h in range(1,7))
            parts.append(x)
        x=np.concatenate(parts);write(audio,44100,(x/max(np.max(np.abs(x)),1)*28000).astype('int16'))
        for dev in ('cpu','gpu'):
            out=Path(td)/(dev+'.json')
            try:
                phase('verify',NAMES[engine]+' / '+dev.upper(),elapsed=0)
                print('Running '+NAMES[engine]+' '+dev.upper()+' inference (not downloading)...',flush=True)
                result=invoke(root,engine,audio,out,dev,heartbeat=True)
                if (dev=='cpu' and result['device']!='cpu') or (dev=='gpu' and result['device'] not in ('cuda','rocm')):raise ValueError('Unexpected inference device')
                labels=validate_smoke(result['rows'],16)
                quality[dev]={'labels':labels,'expected_c': 'C' in labels}
                if 'C' not in labels:print('Quality warning: expected C not detected; inference works. Labels: '+', '.join(labels),flush=True)
                tested.append(dev);hardware[dev]=result.get('hardware',result['device']);print(NAMES[engine],dev,'inference OK:',hardware[dev],flush=True)
            except Exception as e:
                errors[dev]=str(e)[-1800:]
                if dev=='gpu' and 'No CUDA/ROCm device' in str(e):print(NAMES[engine]+' GPU unavailable; CPU result is independent.',flush=True)
                else:print(NAMES[engine],dev,'not verified:',str(e)[-1200:],flush=True)
    (folder/'verification-result.json').write_text(json.dumps({'errors':errors,'devices':tested}),encoding='utf-8')
    if not tested:raise ValueError('No device passed actual inference. CPU: '+errors.get('cpu','Unknown')[-1000:])
    stamp={'engine':engine,'verified':True,'adapter':2,'devices':tested,'hardware':hardware,'quality':quality}
    stamp['weights']=[[f.stat().st_size,f.stat().st_mtime_ns] for f in checkpoint_files(root,engine)]
    marker.write_text(json.dumps(stamp),'utf-8')
    return stamp


def phase(name,file,**extra):
    print('\nCS_PROGRESS '+json.dumps({'phase':name,'file':file,'done':0,'total':0,**extra}),flush=True)

def validate_smoke(rows,duration):
    from external_engines import normalize_label
    from analysis_engine import chord_notes
    labels=[];covered=0
    for row in rows:
        if len(row)!=3:raise ValueError('Malformed inference row')
        s,e=float(row[0]),float(row[1])
        if not math.isfinite(s) or not math.isfinite(e) or e<=s:raise ValueError('Invalid inference interval')
        if min(e,duration)<=max(0,s):continue
        try:
            l=normalize_label(str(row[2]),True);chord_notes(l)
        except ValueError:continue
        if l!='N':
            covered+=min(e,duration)-max(0,s)
            if l not in labels:labels.append(l)
    if not labels or covered<.25:raise ValueError('Inference returned no usable chords on tonal audio; inspect model output before reinstalling.')
    return labels

def valid_weight(path):
    try:
        if not path.is_file() or path.stat().st_size<100000:return False
        with path.open('rb') as f:head=f.read(8)
        return head.startswith(b'PK\x03\x04') or head.startswith(b'\x80')
    except OSError:return False

CHORDNET_REPO='https://github.com/ptnghia-j/ChordMini'

def setup_chordnet(root):
    import urllib.request,re
    from setup_engines import download,unzip_safe,btc_runtime
    folder=engine_dir(root,'chordnet');src=source_path(root,'chordnet');venv=folder/'.venv';py=python_path(root,'chordnet')
    folder.mkdir(parents=True,exist_ok=True)
    for p in (folder,src,venv):
        if p.is_symlink() or (hasattr(p,'is_junction') and p.is_junction()):raise ValueError('Linked model folder refused')
    print('ChordNet (ChordMini). Official repository, local experimental inference. '+CHORDNET_REPO,flush=True)
    if input('Download official ChordNet and install CPU dependencies? [y/N] ').strip().lower()!='y':return
    if not source_complete(root,'chordnet') or not all(valid_weight(f) for f in checkpoint_files(root,'chordnet')):
        revfile=folder/'revision.txt'
        rev=revfile.read_text('utf-8').strip() if revfile.is_file() else ''
        if not re.fullmatch('[a-f0-9]{40}',rev):
            phase('prepare','ChordNet: official revision')
            req=urllib.request.Request('https://api.github.com/repos/ptnghia-j/ChordMini/commits/main',headers={'User-Agent':'ChordStudio setup','Accept':'application/vnd.github+json'})
            with urllib.request.urlopen(req,timeout=45) as r:rev=json.load(r)['sha']
            if not re.fullmatch('[a-f0-9]{40}',rev):raise ValueError('Invalid official revision')
            revfile.write_text(rev,'utf-8')
        archive=download(CHORDNET_REPO+'/archive/'+rev+'.zip',folder/('ChordMini-'+rev+'.zip'))
        phase('extract',archive.name)
        with tempfile.TemporaryDirectory(dir=folder) as td:
            unzip_safe(archive,Path(td));candidates=[p for p in Path(td).iterdir() if (p/'src/evaluation/test.py').is_file()]
            if len(candidates)!=1:raise ValueError('Unexpected ChordNet archive')
            candidate=candidates[0];weight=candidate/'checkpoints'/'2e1d_model_best.pth'
            if not valid_weight(weight):
                download('https://media.githubusercontent.com/media/ptnghia-j/ChordMini/'+rev+'/checkpoints/2e1d_model_best.pth',weight) if not weight.exists() else None
                if not valid_weight(weight):
                    weight.unlink(missing_ok=True);download('https://raw.githubusercontent.com/ptnghia-j/ChordMini/'+rev+'/checkpoints/2e1d_model_best.pth',weight)
            if not valid_weight(weight):raise ValueError('Official ChordNet checkpoint is missing or is a Git LFS pointer')
            if src.exists():src.rename(folder/('source-backup-'+str(time.time_ns())))
            shutil.move(str(candidate),str(src))
    if not source_complete(root,'chordnet') or not all(valid_weight(f) for f in checkpoint_files(root,'chordnet')):raise ValueError('Incomplete ChordNet files')
    if py.is_file():
        try:verify(root,'chordnet');return
        except Exception as e:print('Existing ChordNet verification failed:',e,flush=True)
    if venv.exists() and input('Back up existing ChordNet Python and install CPU packages? [y/N] ').strip().lower()!='y':return
    runtime=btc_runtime('ChordNet');backup=None
    if venv.exists():backup=folder/('.venv-backup-'+str(time.time_ns()));venv.rename(backup)
    try:
        phase('prepare','ChordNet Python');subprocess.run(runtime+['-m','venv',str(venv)],check=True)
        pip=install_command(str(py))
        subprocess.run(pip+['--upgrade','pip>=25.1'],check=True)
        pip=install_command(py)
        phase('prepare','ChordNet PyTorch CPU');subprocess.run(pip+['torch==2.9.1','--index-url','https://download.pytorch.org/whl/cpu'],check=True)
        phase('prepare','ChordNet dependencies');subprocess.run(pip+['-r',str(src/'requirements.txt')],check=True)
        verify(root,'chordnet')
    except Exception:
        (folder/'verified.json').unlink(missing_ok=True)
        if backup is not None:
            if venv.exists():venv.rename(folder/('.venv-failed-'+str(time.time_ns())))
            backup.rename(venv)
        raise


def setup_lv_chordia(root):
    folder=engine_dir(root,'lv-chordia');folder.mkdir(parents=True,exist_ok=True)
    venv=folder/'.venv';py=python_path(root,'lv-chordia');marker=folder/'verified.json'
    if venv.is_symlink() or (hasattr(venv,'is_junction') and venv.is_junction()):
        raise ValueError('LV-Chordia environment is linked. Use Verify or select a dedicated engine folder.')
    backup=None
    if venv.exists():
        print('Existing LV-Chordia environment found: '+str(venv),flush=True)
        if input('Verify and reuse existing LV-Chordia environment first? [y/N] ').strip().lower()!='y':return
        if py.is_file():
            try:
                verify(root,'lv-chordia');return
            except Exception as e:print('Existing LV-Chordia verification failed:',e,flush=True)
        else:print('Existing LV-Chordia environment is incomplete (Python missing).',flush=True)
        print('Repair will preserve the old environment as a backup and install a new CPU environment. GPU packages in the backup will not be modified.',flush=True)
        if input('Back up existing environment and install LV-Chordia CPU? [y/N] ').strip().lower()!='y':return
    else:
        print('LV-Chordia 1.1.0 (PyPI snapshot) + CPU PyTorch; substantial disk space may be required.',flush=True)
        if input('Download and install LV-Chordia and CPU PyTorch? [y/N] ').strip().lower()!='y':return
    # Torch 2.7.1 wheels support Python 3.11/3.12. The app can use a newer runtime.
    from setup_engines import btc_runtime
    runtime=btc_runtime('LV-Chordia')
    if venv.exists():
        backup=folder/('.venv-backup-'+str(time.time_ns()));venv.rename(backup)
        print('Previous LV-Chordia environment preserved at:',backup,flush=True)
    try:
        marker.unlink(missing_ok=True)
        phase('prepare','LV-Chordia Python environment');subprocess.run(runtime+['-m','venv',str(venv)],check=True)
        subprocess.run(install_command(str(py))+['--upgrade','pip>=25.1'],check=True)
        phase('prepare','LV-Chordia PyTorch CPU');subprocess.run(install_command(str(py))+['torch==2.7.1','--index-url','https://download.pytorch.org/whl/cpu'],check=True)
        phase('prepare','LV-Chordia 1.1.0');subprocess.run(install_command(str(py))+['lv-chordia==1.1.0','torch==2.7.1'],check=True)
        verify(root,'lv-chordia')
    except Exception:
        marker.unlink(missing_ok=True)
        if backup is not None:
            if venv.exists():
                failed=folder/('.venv-failed-'+str(time.time_ns()));venv.rename(failed)
                print('Failed installation preserved at:',failed,flush=True)
            backup.rename(venv);print('Previous LV-Chordia environment restored.',flush=True)
        raise

