"""Portable engine discovery and real subprocess adapters. Never downloads on analysis."""
from pathlib import Path
import os, sys, subprocess, shutil, re, csv, io, json, tempfile, time, math
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
import engine_storage
ENGINES=engine_storage.selected_root()
engine_storage.ensure_subfolders(ENGINES)

def set_engine_root(path):
    global ENGINES
    ENGINES=Path(path).resolve()
    os.environ['CHORDSTUDIO_ENGINE_DIR']=str(ENGINES)
    _sonic_list.cache_clear()
    _vamp_probe.cache_clear()
    _btc_python_probe.cache_clear()

CHORD='vamp:nnls-chroma:chordino:simplechord'
QM='vamp:qm-vamp-plugins:qm-barbeattracker:beats'
NAMES='C C# D D# E F F# G G# A A# B'.split()
QUALS={'maj':'','major':'','min':'m','minor':'m','min7':'m7','min6':'m6','maj6':'6','hdim7':'m7b5','minmaj7':'mMaj7','min(maj7)':'mMaj7','dim7':'dim7','maj7':'maj7','7':'7','sus':'sus4','sus2':'sus2','sus4':'sus4','aug':'aug','dim':'dim','m':'m','m7':'m7','m6':'m6','6':'6','m7b5':'m7b5','mMaj7':'mMaj7','5':'5','add9':'add9','maj9':'maj9','min9':'m9','m9':'m9','9':'9','7sus4':'7sus4','11':'11','13':'13','min11':'m11','min13':'m13','maj11':'maj11','maj13':'maj13','m11':'m11','m13':'m13','':'','+':'aug','o':'dim'}

def pc(s):return ({'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[s[0]]+s.count('#')-s.count('b'))%12

def normalize_label(label,triads=False):
    label=label.strip().replace('♯','#').replace('♭','b')
    if label in ('N','X','No chord','no chord',''):return 'N'
    m=re.fullmatch(r'([A-G][#b]?)(?::)?([^/]*)(?:/(.*))?',label)
    if not m:raise ValueError('Unknown external chord: '+label)
    root=pc(m[1]);q=QUALS.get(m[2]);bass=m[3]
    if q is None:raise ValueError('Unsupported external chord quality: '+label)
    if triads:q='m' if q.startswith('m') and not q.startswith('maj') or q.startswith('dim') else ''
    suffix=''
    if bass and not triads:
        if re.fullmatch('[A-G][#b]?',bass):bp=pc(bass)
        else:
            d=re.fullmatch(r'([#b]*)([1-7])',bass)
            if not d:raise ValueError('Unsupported bass: '+label)
            bp=(root+[0,2,4,5,7,9,11][int(d[2])-1]+d[1].count('#')-d[1].count('b'))%12
        if bp!=root:suffix='/'+NAMES[bp]
    return NAMES[root]+q+suffix

def sonic_candidates():
    found=[]
    configured=os.environ.get('SONIC_ANNOTATOR')
    if configured:found.append(Path(configured))
    for name in ('sonic-annotator.exe','sonic-annotator'):
        found.extend(sorted((engine_storage.engine_dir(ENGINES,'sonic-annotator')).rglob(name)))
        p=shutil.which(name)
        if p:found.append(Path(p))
    return list(dict.fromkeys(p.resolve() for p in found if p.is_file()))

def vamp_env():
    env=os.environ.copy()
    dirs=[]
    for sub in ('chordino','qm-vamp'):
        for pat in ('*.dll','*.so','*.dylib'):
            dirs.extend(p.parent for p in (engine_storage.engine_dir(ENGINES,sub)).rglob(pat))
    # Local directories are searched first; preserve standard install locations too.
    if os.name=='nt':
        for k in ('ProgramW6432','ProgramFiles','ProgramFiles(x86)'):
            if os.environ.get(k):dirs.append(Path(os.environ[k])/'Vamp Plugins')
    else:dirs.extend([Path.home()/'vamp',Path.home()/'.vamp',Path('/usr/local/lib/vamp'),Path('/usr/lib/vamp'),Path('/usr/lib/x86_64-linux-gnu/vamp')])
    for k in ('VAMP_PATH','VAMP_PATH_32'):
        paths=list(dict.fromkeys([str(d) for d in dirs if d.is_dir()]+[p for p in env.get(k,'').split(os.pathsep) if p]))
        if paths:env[k]=os.pathsep.join(paths)
    return env

def run(args,timeout=600,env=None,cwd=None):
    return subprocess.run([str(x) for x in args],capture_output=True,encoding='utf-8',errors='replace',timeout=timeout,env=env,cwd=cwd,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))

@lru_cache(maxsize=8)
def _sonic_list(exe,stamp):
    try:
        p=run([exe,'-l'],30,vamp_env(),Path(exe).parent)
        return set(re.findall(r'vamp:[\w.-]+:[\w.-]+:[\w.-]+',p.stdout+'\n'+p.stderr)) if p.returncode==0 else set()
    except (OSError,subprocess.SubprocessError):return set()

def vamp_hosts(target):
    for exe in sonic_candidates():
        if target in _sonic_list(str(exe),int(time.monotonic()//30)):yield exe

def find_transform(target):
    for exe in vamp_hosts(target):return exe,target
    raise ValueError('Khong tim thay '+target+'. Chay 1-Install-Engines.bat hoac 2-Check-Engines.bat. Kiem tra DLL x86/x64.')

def parse_vamp_csv(text):
    # --csv-stdout normally prepends a filename on the first row and an
    # empty field on following rows. Also accept legacy timestamp-first CSV.
    rows=[]
    for row in csv.reader(io.StringIO(text)):
        if not row:continue
        i=0
        try:float(row[0])
        except ValueError:i=1
        try:
            start=float(row[i])
            if math.isfinite(start) and len(row)>i+1:rows.append((start,row[i+1:]))
        except (ValueError,IndexError):pass
    return rows


def _vamp_run(exe,path,target,timeout=600):
    # Avoid optional flags unsupported by older Sonic Annotator builds.
    p=run([exe,'-d',target,path,'-w','csv','--csv-stdout'],timeout,vamp_env(),exe.parent)
    if p.returncode:raise ValueError('Sonic Annotator: '+(p.stderr or p.stdout)[-1000:])
    rows=parse_vamp_csv(p.stdout)
    if not rows:raise ValueError('Vamp returned no features: '+target)
    return rows


def vamp_rows(path,target):
    errors=[]
    for exe in vamp_hosts(target):
        try:return _vamp_run(exe,path,target)
        except (ValueError,OSError,subprocess.SubprocessError) as e:errors.append(str(e))
    if errors:raise ValueError('; '.join(errors)[-2000:])
    find_transform(target)


@lru_cache(maxsize=16)
def _vamp_probe(exe,target,root,stamp):
    # A listing alone does not prove that the CLI can actually analyze audio.
    try:
        import numpy as np
        from scipy.io.wavfile import write
        with tempfile.TemporaryDirectory(prefix='chordstudio-vamp-test-') as d:
            wav=Path(d)/'test.wav'; sr=44100; t=np.arange(sr*12)/sr
            x=sum(np.sin(2*np.pi*f*t) for f in (261.6256,329.6276,391.9954))*.12
            phase=t%.5; x+=.4*np.exp(-phase*55)*np.sin(2*np.pi*180*t)
            x+=.22*np.exp(-phase*100)*np.random.default_rng(0).uniform(-1,1,len(t))
            write(wav,sr,(np.clip(x,-1,1)*32767).astype('int16'))
            rows=_vamp_run(Path(exe),wav,target,30)
        if target==CHORD:
            for _,row in rows:
                try:
                    if normalize_label(row[-1])!='N':break
                except (IndexError,ValueError):pass
            else:raise ValueError('No usable chord features')
        elif len(rows)<4:raise ValueError('Too few beat features')
        return ''
    except Exception as e:return str(e)[-1000:]


def vamp_status(target):
    errors=[]
    try:
        for exe in vamp_hosts(target):
            error=_vamp_probe(str(exe),target,str(ENGINES),exe.stat().st_mtime_ns)
            if not error:return ''
            errors.append(error)
        if errors:return '; '.join(errors)[-2000:]
        find_transform(target)
    except (ValueError,OSError) as e:return str(e)
    return 'No usable Vamp host'

def chordino_segments(path,duration,triads=False):
    changes=[];unsupported=[]
    for s,row in vamp_rows(path,CHORD):
        if not row:continue
        try:l=normalize_label(row[-1],triads)
        except ValueError:unsupported.append(row[-1]);continue
        changes.append((max(0,s),l))
    changes=sorted(dict(changes).items());out=[]
    for i,(s,l) in enumerate(changes):
        e=min(duration,changes[i+1][0] if i+1<len(changes) else duration)
        if e>s:out.append((s,e,l))
    if not out:raise ValueError('Chordino produced no usable chords.')
    return out,unsupported

def qm_beat_map(path,meter):
    """Keep actual tracked beat timestamps; never fit them to constant tempo."""
    import numpy as np
    times=[];counts=[]
    for t,row in vamp_rows(path,QM):
        if not math.isfinite(t) or t<0 or (times and t<=times[-1]+.04):continue
        times.append(t)
        try:counts.append(int(float(row[-1])))
        except (ValueError,IndexError):counts.append(None)
    if len(times)<4:raise ValueError('QM returned too few beats.')
    beats=np.asarray(times);period=float(np.median(np.diff(beats)));bpm=60/period
    if not 35<=bpm<=250:raise ValueError('QM tempo out of range.')
    # A label of 1 indicates a downbeat only when the counter follows 1..4.
    seq=[(i,c) for i,c in enumerate(counts) if c in (1,2,3,4)]
    plausible=sum(1 for (i,c),(j,d) in zip(seq,seq[1:]) if j==i+1 and d==c%4+1)
    down=next((i%meter for i,c in seq if c==1),None) if meter==4 and plausible>=max(2,len(seq)*.55) else None
    return bpm,beats,down


def qm_grid(path,meter):
    bpm,beats,down=qm_beat_map(path,meter)
    return bpm,float(beats[0]),down,0.

def btc_python():
    v=engine_storage.engine_dir(ENGINES,'btc')/'.venv';return v/('Scripts/python.exe' if os.name=='nt' else 'bin/python')

@lru_cache(maxsize=8)
def _btc_python_probe(path,stamp):
    try:return run([path,'-I','-c','import sys; assert sys.version_info[:2] in ((3,11),(3,12)); assert sys.maxsize>2**32'],15).returncode==0
    except (OSError,subprocess.SubprocessError):return False

def btc_python_usable():
    p=btc_python()
    return p.is_file() and _btc_python_probe(str(p),int(time.monotonic()//30))

def btc_source():
    for d,dirs,files in os.walk(engine_storage.engine_dir(ENGINES,'btc')):
        dirs[:]=sorted(x for x in dirs if not x.startswith('.') and x!='__pycache__')
        p=Path(d)
        if 'btc_model.py' in files and 'run_config.yaml' in files and (p/'utils').is_dir():return p
    return None

def btc_ready():
    s=btc_source()
    try:
        if not btc_python().is_file() or s is None:return False
        stamp=json.loads((engine_storage.engine_dir(ENGINES,'btc')/'verified.json').read_text(encoding='utf-8'))
        weight=s/'test'/'btc_model_large_voca.pt'
        return bool(stamp.get('tested') and stamp.get('source')==str(s.relative_to(engine_storage.engine_dir(ENGINES,'btc'))) and stamp.get('size')==weight.stat().st_size and stamp.get('mtime')==weight.stat().st_mtime_ns and btc_python_usable())
    except (OSError,ValueError,TypeError):return False

def btc_segments(path,duration,triads=False):
    if not btc_ready():raise ValueError('BTC chua duoc kiem tra. Use Settings > BTC AI > Install.')
    with tempfile.TemporaryDirectory(prefix='chordstudio-btc-') as d:
        result=Path(d)/'chords.json'; p=run([btc_python(),ROOT/'btc_runner.py','--source',btc_source(),'--audio',Path(path).resolve(),'--out',result],1200)
        if p.returncode or not result.is_file():raise ValueError('BTC failed: '+(p.stderr or p.stdout)[-800:])
        rows=json.loads(result.read_text(encoding='utf-8'))
    out=[];unsupported=[]
    for s,e,l in rows:
        try:l=normalize_label(l,triads)
        except ValueError:unsupported.append(l);continue
        s=max(0,float(s));e=min(duration,float(e))
        if e>s:out.append((s,e,l))
    if not out:raise ValueError('BTC returned no usable chords.')
    return out,unsupported

def apply_segments(cells,segments):
    """Choose max overlap with beat cell, not simply latest onset. Preserve gaps."""
    from collections import defaultdict
    segments=sorted(segments);j=0
    for cell in cells:
        s,e=cell['start'],cell['end']; votes=defaultdict(float)
        while j<len(segments) and segments[j][1]<=s:j+=1
        k=j
        while k<len(segments) and segments[k][0]<e:
            a,b,l=segments[k];votes[l]+=max(0,min(e,b)-max(s,a));k+=1
        if not votes:cell.update(chord='N',confidence=None,alternatives=[])
        else:
            ranked=sorted(votes,key=votes.get,reverse=True);cell.update(chord=ranked[0],confidence=None,alternatives=ranked[1:4])

def capabilities():
    found={}
    for name,t in [('qm',QM)]:
        found[name]=not vamp_status(t)
    import ai_engines
    found['btc']=btc_ready();found['local']=True
    for name in ('chordnet','lv-chordia'):
        found[name]=ai_engines.ready(ENGINES,name)
    found['devices']={name:ai_engines.devices(ENGINES,name) for name in ('chordnet','lv-chordia')}
    found['installation']={name:ai_engines.installed_state(ENGINES,name) for name in ('chordnet','lv-chordia')}
    folder=engine_storage.engine_dir(ENGINES,'btc');src=btc_source();py=btc_python()
    weights=int(bool(src and ai_engines.valid_weight(src/'test'/'btc_model_large_voca.pt')))
    files=folder.is_dir() and any(folder.iterdir())
    site=folder/'.venv'/'Lib'/'site-packages' if os.name=='nt' else next(iter((folder/'.venv'/'lib').glob('python*/site-packages')),folder/'.venv'/'missing')
    complete=bool(src and weights and py.is_file() and (site/'torch').is_dir() and (site/'librosa').is_dir() and (site/'yaml').is_dir())
    found['installation']['btc']={'state':'ready' if found['btc'] else 'installed' if complete else 'partial' if files else 'missing','files':bool(files),'complete':complete or found['btc'],'weights':weights,'expected':1}
    found['devices']['btc']=['cpu'] if found['btc'] else []
    local=any(any((engine_storage.engine_dir(ENGINES,n)).iterdir()) for n in ('sonic-annotator','qm-vamp','vamp-pack') if (engine_storage.engine_dir(ENGINES,n)).is_dir())
    import rhythm_ai
    found['auto']=True
    for mode in ('beat','casm'):
        found[mode]=rhythm_ai.ready(ENGINES,mode);found['devices'][mode]=rhythm_ai.devices(ENGINES,mode)
    found['installation']['beat-this']=rhythm_ai.installed_state(ENGINES)
    found['installation']['vamp']={'state':'ready' if found['qm'] else 'partial' if local else 'missing','files':local,'complete':found['qm']}
    import sound_ai
    for name in sound_ai.NAMES:
        found[name]=sound_ai.ready(ENGINES,name);found['devices'][name]=['cpu'] if found[name] else [];found['installation'][name]=sound_ai.installed_state(ENGINES,name)
    return found
