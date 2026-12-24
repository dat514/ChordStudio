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
    _btc_python_probe.cache_clear()

CHORD='vamp:nnls-chroma:chordino:simplechord'
QM='vamp:qm-vamp-plugins:qm-barbeattracker:beats'
NAMES='C C# D Eb E F F# G Ab A Bb B'.split()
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
        found.extend(sorted((ENGINES/'sonic-annotator').rglob(name)))
        p=shutil.which(name)
        if p:found.append(Path(p))
    return list(dict.fromkeys(p.resolve() for p in found if p.is_file()))

def vamp_env():
    env=os.environ.copy()
    dirs=[]
    for sub in ('chordino','qm-vamp'):
        for pat in ('*.dll','*.so','*.dylib'):
            dirs.extend(p.parent for p in (ENGINES/sub).rglob(pat))
    # Local directories are searched first; preserve standard install locations too.
    if os.name=='nt':
        for k in ('ProgramW6432','ProgramFiles','ProgramFiles(x86)'):
            if os.environ.get(k):dirs.append(Path(os.environ[k])/'Vamp Plugins')
    else:
        dirs.extend([Path.home()/'vamp',Path.home()/'.vamp',Path('/usr/local/lib/vamp'),Path('/usr/lib/vamp'),Path('/usr/lib/x86_64-linux-gnu/vamp')])
        if sys.platform=='darwin':dirs.extend([Path.home()/'Library/Audio/Plug-Ins/Vamp',Path('/Library/Audio/Plug-Ins/Vamp')])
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

def find_transform(target):
    for exe in sonic_candidates():
        if target in _sonic_list(str(exe),int(time.monotonic()//30)):return exe,target
    raise ValueError('Khong tim thay '+target+'. Chay 1-Install-Engines.bat hoac 2-Check-Engines.bat. Kiem tra DLL x86/x64.')

def vamp_rows(path,target):
    exe,t=find_transform(target)
    p=run([exe,'-d',t,path,'-w','csv','--csv-stdout','--csv-omit-filenames'],600,vamp_env(),exe.parent)
    if p.returncode:raise ValueError('Sonic Annotator: '+p.stderr[-700:])
    rows=[]
    for r in csv.reader(io.StringIO(p.stdout)):
        try:
            s=float(r[0]);
            if math.isfinite(s):rows.append((s,r[1:]))
        except (ValueError,IndexError):pass
    if not rows:raise ValueError('Vamp returned no features: '+target)
    return rows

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

def qm_grid(path,meter):
    # Default QM bar tracker uses 4/4. For other meters use local bar phase.
    rows=vamp_rows(path,QM)
    times=[];counts=[]
    for s,row in rows:
        if s<0 or (times and s<=times[-1]+.04):continue
        times.append(s)
        try:counts.append(int(float(row[-1])))
        except (ValueError,IndexError):counts.append(None)
    if len(times)<4:raise ValueError('QM returned too few beats.')
    import numpy as np
    t=np.asarray(times); periods=np.diff(t); period=float(np.median(periods)); bpm=60/period
    if not 35<=bpm<=250:raise ValueError('QM tempo out of range.')
    indices=np.r_[0,np.cumsum(np.maximum(1,np.rint(periods/period)).astype(int))]
    slope,intercept=np.polyfit(indices,t,1)
    fit=float(np.median(np.abs(t-(indices*slope+intercept))))
    if slope>0 and 35<=60/slope<=250 and fit<.075:period=float(slope);first=float(intercept%period)
    else:first=float(t[0]%period)
    if first>period-.025:first=0.
    down=None
    if meter==4:
        for s,c in zip(times,counts):
            if c==1:down=int(round((s-first)/period))%meter;break
    return 60/period,first,down,fit

def btc_python():
    v=ENGINES/'btc'/'.venv';return v/('Scripts/python.exe' if os.name=='nt' else 'bin/python')

@lru_cache(maxsize=8)
def _btc_python_probe(path,stamp):
    try:return run([path,'-I','-c','import sys; assert sys.version_info[:2] in ((3,11),(3,12)); assert sys.maxsize>2**32'],15).returncode==0
    except (OSError,subprocess.SubprocessError):return False

def btc_python_usable():
    p=btc_python()
    return p.is_file() and _btc_python_probe(str(p),int(time.monotonic()//30))

def btc_source():
    for d,dirs,files in os.walk(ENGINES/'btc'):
        dirs[:]=sorted(x for x in dirs if not x.startswith('.') and x!='__pycache__')
        p=Path(d)
        if 'btc_model.py' in files and 'run_config.yaml' in files and (p/'utils').is_dir():return p
    return None

def btc_ready():
    s=btc_source()
    try:
        if not btc_python().is_file() or s is None:return False
        stamp=json.loads((ENGINES/'btc'/'verified.json').read_text(encoding='utf-8'))
        weight=s/'test'/'btc_model_large_voca.pt'
        return bool(stamp.get('tested') and stamp.get('source')==str(s.relative_to(ENGINES/'btc')) and stamp.get('size')==weight.stat().st_size and stamp.get('mtime')==weight.stat().st_mtime_ns and btc_python_usable())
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
    for name,t in [('chordino',CHORD),('qm',QM)]:
        try:find_transform(t);found[name]=True
        except ValueError:found[name]=False
    import ai_engines
    found['btc']=btc_ready();found['local']=True;found['low']=True
    for name in ('mid','ultra'):
        found[name]=ai_engines.ready(ENGINES,name)
    found['devices']={name:ai_engines.devices(ENGINES,name) for name in ('mid','ultra')}
    return found
