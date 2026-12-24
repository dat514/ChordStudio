"""Optional model adapters. No implicit model download, no silent AI fallback."""
import json, math, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAMES = {'mid':'LV-Chordia', 'ultra':'ChordFormer'}
DEVICES = ('auto','cpu','gpu')

def python_path(root, engine):
    return Path(root)/engine/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')

def source_path(root):
    return Path(root)/'ultra'/'source'

def checkpoint_files(root):
    src=source_path(root)
    return [src/'cache_data'/f'chordformer_head16(1.0,1.0)_s{i}.best.sdict' for i in range(5)]

def ready(root, engine):
    try:
        p=Path(root)/engine/'verified.json'; info=json.loads(p.read_text('utf-8'))
        if not python_path(root,engine).is_file() or info.get('engine')!=engine or info.get('verified') is not True or info.get('adapter')!=1:return False
        if engine=='ultra':
            if not (source_path(root)/'chord_recognition.py').is_file():return False
            if info.get('weights')!=[[f.stat().st_size,f.stat().st_mtime_ns] for f in checkpoint_files(root)]:return False
        return True
    except (OSError,ValueError,TypeError):return False

def devices(root,engine):
    if not ready(root,engine):return []
    try:return json.loads((Path(root)/engine/'verified.json').read_text('utf-8')).get('devices',[])
    except (OSError,ValueError):return []

def invoke(root,engine,audio,out,device='auto'):
    if device not in DEVICES:raise ValueError('Invalid AI device')
    py=python_path(root,engine)
    if not py.is_file():raise ValueError('Missing model Python environment')
    env=os.environ.copy();env['PYTHONIOENCODING']='utf-8';env['PYTHONNOUSERSITE']='1'
    # FFmpeg bundled by the app can be used by dependencies via its actual path.
    from analysis_engine import ffmpeg
    env['PATH']=str(Path(ffmpeg()).parent)+os.pathsep+env.get('PATH','')
    cmd=[str(py),str(ROOT/'ai_worker.py'),'--engine',engine,'--audio',str(Path(audio).resolve()),'--out',str(Path(out).resolve()),'--device',device,'--source',str(source_path(root).resolve())]
    p=subprocess.run(cmd,env=env,capture_output=True,encoding='utf-8',errors='replace',timeout=1800,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode or not Path(out).is_file():raise ValueError(NAMES[engine]+' failed: '+(p.stderr or p.stdout)[-1700:])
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
    folder=Path(root)/engine;folder.mkdir(parents=True,exist_ok=True)
    marker=folder/'verified.json';marker.unlink(missing_ok=True)
    if engine=='ultra' and (not (source_path(root)/'chord_recognition.py').is_file() or any(not f.is_file() or f.stat().st_size<100_000 for f in checkpoint_files(root))):
        raise ValueError('Ultra needs the trusted upstream source and all five real checkpoints in ultra/source/cache_data. See MODEL_SETUP.md.')
    tested=[];hardware={}
    with tempfile.TemporaryDirectory(prefix='chordstudio-model-test-') as td:
        audio=Path(td)/'test.wav';time=np.arange(44100*4)/44100
        x=sum(np.sin(2*np.pi*f*time) for f in (261.6256,329.6276,391.9954))*.16
        write(audio,44100,(x*32767).astype('int16'))
        for dev in ('cpu','gpu'):
            out=Path(td)/(dev+'.json')
            try:
                result=invoke(root,engine,audio,out,dev)
                from external_engines import normalize_label
                labels=[]
                for r in result['rows']:
                    if len(r)!=3:continue
                    try:labels.append(normalize_label(str(r[2]),True))
                    except ValueError:continue
                if 'C' not in labels:raise ValueError('Smoke sample did not include expected C major')
                tested.append(dev);hardware[dev]=result.get('hardware',result['device']);print(NAMES[engine],dev,'inference OK:',hardware[dev],flush=True)
            except Exception as e:print(NAMES[engine],dev,'not verified:',str(e)[-1200:],flush=True)
    if not tested:raise ValueError('No device passed actual inference. Engine is not ready.')
    stamp={'engine':engine,'verified':True,'adapter':1,'devices':tested,'hardware':hardware}
    if engine=='ultra':stamp['weights']=[[f.stat().st_size,f.stat().st_mtime_ns] for f in checkpoint_files(root)]
    marker.write_text(json.dumps(stamp),'utf-8')
    return stamp


def setup_mid(root):
    folder=Path(root)/'mid';folder.mkdir(parents=True,exist_ok=True)
    print('LV-Chordia 1.1.0 (published PyPI snapshot). Model + CPU PyTorch can require substantial disk space. Existing GPU environments can be verified separately.',flush=True)
    if input('Download and install LV-Chordia and CPU PyTorch from PyPI/PyTorch? [y/N] ').strip().lower()!='y':return
    py=python_path(root,'mid')
    if py.is_file():
        raise ValueError('A MID environment already exists. Use Verify to reuse it, or delete it explicitly before reinstalling.')
    subprocess.run([sys.executable,'-m','venv',str(folder/'.venv')],check=True)
    (folder/'verified.json').unlink(missing_ok=True)
    # Install CPU build explicitly; never replace a user-prepared GPU environment automatically.
    torch_args=[str(py),'-m','pip','install','--progress-bar','raw','torch==2.7.1']
    if sys.platform!='darwin':torch_args+=['--index-url','https://download.pytorch.org/whl/cpu']
    subprocess.run(torch_args,check=True)
    subprocess.run([str(py),'-m','pip','install','--progress-bar','raw','lv-chordia==1.1.0','torch==2.7.1'],check=True)
    verify(root,'mid')
