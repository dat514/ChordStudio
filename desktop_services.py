"""Local-only settings API for fixed maintenance actions; no arbitrary commands."""
from pathlib import Path
import json, os, sys, subprocess, threading, queue, uuid, time, shutil, re
import updater, artwork
from external_engines import capabilities, _sonic_list
import external_engines, engine_storage
ROOT=Path(__file__).resolve().parent
STATE=Path(os.environ.get('CHORDSTUDIO_HOME',ROOT))/'data'; LOGS=STATE/'logs'; LOGS.mkdir(parents=True,exist_ok=True)
LOCK=threading.RLock(); TASK=None
PREF=STATE/'desktop-settings.json'

def _defaults(o):
    if not isinstance(o,dict):o={}
    return {'engine':o.get('engine') if o.get('engine') in ('local','chordino','btc','mid','ultra','low') else 'low','device':o.get('device') if o.get('device') in ('auto','cpu','gpu') else 'auto','rhythm_engine':o.get('rhythm_engine') if o.get('rhythm_engine') in ('local','qm') else 'local','meter':o.get('meter') if o.get('meter') in (3,4,6) else 4,'subdivision':o.get('subdivision') if o.get('subdivision') in (1,2) else 1,'detail':'triads' if o.get('detail')=='triads' else 'extended'}

def preferences():
    with LOCK:
        try:
            raw=json.loads(PREF.read_text('utf-8'))
            if not isinstance(raw,dict):raw={}
        except (OSError,ValueError):raw={}
        result={'onlineArtwork':bool(raw.get('onlineArtwork',True))}
        if raw.get('language') in ('vi','en'):result['language']=raw['language']
        if 'analysisDefaults' in raw:result['analysisDefaults']=_defaults(raw['analysisDefaults'])
        return result

def configure(obj):
    with LOCK:
        v=preferences()
        if 'onlineArtwork' in obj:v['onlineArtwork']=bool(obj['onlineArtwork'])
        if obj.get('language') in ('vi','en'):v['language']=obj['language']
        if 'analysisDefaults' in obj:v['analysisDefaults']=_defaults(obj['analysisDefaults'])
        tmp=PREF.with_suffix('.tmp');tmp.write_text(json.dumps(v),encoding='utf-8');tmp.replace(PREF);return v

def storage_status():
    home=Path(os.environ.get('CHORDSTUDIO_HOME',ROOT)).resolve()
    cfg=os.environ.get('CHORDSTUDIO_STORAGE_CONFIG'); exe=os.environ.get('CHORDSTUDIO_LAUNCHER')
    next_home=home
    if cfg:
        try:
            candidate=Path(json.loads(Path(cfg).read_text('utf-8'))['home'])
            if candidate.is_absolute():next_home=candidate
        except (OSError,ValueError,KeyError,TypeError):pass
    return {'home':str(home),'nextHome':str(next_home),'engines':str(external_engines.ENGINES.resolve()),'runtime':str(home/'runtime'),'changeAvailable':bool(os.name=='nt' and exe and Path(exe).is_file() and cfg),'openAvailable':os.name=='nt' or bool(shutil.which('open' if sys.platform=='darwin' else 'xdg-open')),'restartRequired':os.path.normcase(str(home))!=os.path.normcase(str(next_home))}

def open_folder(path):
    if os.name=='nt':os.startfile(str(path))
    else:
        cmd=shutil.which('open' if sys.platform=='darwin' else 'xdg-open')
        if not cmd:raise ValueError('No system file manager opener found.')
        subprocess.Popen([cmd,str(path)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

def storage_action(action):
    state=storage_status()
    if action=='open':
        open_folder(state['home']);return state
    if action!='choose' or not state['changeAvailable']:raise ValueError('Run ChordStudio.exe to choose a storage folder.')
    # Only invoke the original launcher; no arbitrary path or command from HTTP.
    result=subprocess.run([os.environ['CHORDSTUDIO_LAUNCHER'],'--choose-storage'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=600)
    if result.returncode:raise RuntimeError(result.stderr.strip() or 'Folder selection failed.')
    return storage_status()

def engine_location(obj):
    action=obj.get('action')
    if action=='scan':return {'matches':engine_storage.discover(obj.get('path') or None)}
    if action=='browse':
        exe=os.environ.get('CHORDSTUDIO_LAUNCHER')
        if os.name!='nt' or not exe or not Path(exe).is_file():raise ValueError('Paste the full path to a folder.')
        initial=engine_storage.clean_path(obj.get('path') or str(external_engines.ENGINES))
        while not initial.is_dir() and initial!=initial.parent:initial=initial.parent
        result=subprocess.run([exe,'--browse-engine-folder',str(initial)],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=600)
        if result.returncode:raise RuntimeError(result.stderr.strip() or 'Folder selection failed.')
        return json.loads(result.stdout)
    if action=='open':
        open_folder(external_engines.ENGINES);return {'ok':True}
    if action not in ('new','reuse') or obj.get('confirmed') is not True:raise ValueError('Confirm engine location first.')
    with LOCK:
        if active():raise ValueError('Wait for engine maintenance to finish.')
        root=engine_storage.choose(obj.get('path'),action)
        external_engines.set_engine_root(root)
        return {'storage':engine_storage.status(root),'capabilities':capabilities()}

def status():
    with LOCK:return {'version':updater.current()['version'],'instance':__import__('hashlib').sha256(str(ROOT).lower().encode()).hexdigest()[:20],'repo':'https://github.com/'+updater.REPO,'prefs':preferences(),'storage':storage_status(),'engineStorage':engine_storage.status(external_engines.ENGINES),'busy':TASK is not None and TASK['state']=='running'}

def active():return status()['busy']

def task_status():
    with LOCK:
        if TASK is None:return {'state':'idle','log':'','id':''}
        return {k:v for k,v in TASK.items() if k not in ('process','input')}

def append(t,s):
    with LOCK:
        t['log']=(t['log']+s)[-60000:]
        with (LOGS/'maintenance.log').open('a',encoding='utf-8') as f:f.write(s)

def launch(action,engine=None):
    global TASK
    valid={'install':('vamp','btc','all','youtube','mid'),'check':(None,), 'fix':('btc','vamp','mid','ultra'), 'delete':('btc','vamp','mid','ultra')}
    if action not in valid or engine not in valid[action]:raise ValueError('Unsupported maintenance action')
    if action=='install' and engine!='youtube' and not engine_storage.status(external_engines.ENGINES)['configured'] and not engine_storage.evidence(external_engines.ENGINES):raise ValueError('Choose an engine download folder in Settings first.')
    with LOCK:
        if active():raise ValueError('A maintenance task is already running')
        TASK={'id':uuid.uuid4().hex,'state':'running','action':action,'log':'','result':None,'process':None,'prompt':None,'question':'','progress':None,'input':queue.Queue()};t=TASK
    threading.Thread(target=work,args=(t,action,engine),daemon=True).start();return task_status()

def send_input(task_id,value):
    with LOCK:
        if not TASK or TASK['id']!=task_id or TASK['state']!='running' or not TASK['process']:raise ValueError('No interactive setup running')
        prompt=TASK.get('prompt')
        if not prompt:raise ValueError('Wait for a question in the log')
        if value not in (('y','n') if prompt=='yesno' else ('',)):raise ValueError('Use the response requested by the current prompt')
        TASK['prompt']=None;TASK['question']='';TASK['input'].put(value);return {'ok':True}

def run_setup(t,args):
    env=os.environ.copy();env['PYTHONIOENCODING']='utf-8';env['PYTHONUNBUFFERED']='1'
    exe=Path(sys.executable)
    if exe.name.lower()=='pythonw.exe':exe=exe.with_name('python.exe')
    p=subprocess.Popen([str(exe),'-u',str(ROOT/'setup_engines.py'),*args],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace',bufsize=0,env=env,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    with LOCK:t['process']=p
    def feed():
        while p.poll() is None:
            try:s=t['input'].get(timeout=.2)
            except queue.Empty:continue
            try:p.stdin.write(s+'\n');p.stdin.flush()
            except (OSError,ValueError):break
    threading.Thread(target=feed,daemon=True).start()
    # read one character to expose input() prompts (no newline); buffer log writes
    # in chunks, not per character, using binary pipe read1 on a buffered reader.
    buf='';tail='';line='';last=time.monotonic()
    while True:
        ch=p.stdout.read(1)
        if not ch:break
        buf+=ch;tail=(tail+ch)[-500:];line=(line+ch)[-16000:]
        if ch in '\r\n':
            value=line.strip();line=''
            try:
                if value.startswith('CS_PROGRESS '):
                    progress=json.loads(value[12:])
                    with LOCK:t['progress']=progress
                else:
                    m=re.search(r'Progress (\d+) of (\d+)',value)
                    if m:
                        with LOCK:t['progress']={'file':'Python package','done':int(m[1]),'total':int(m[2])}
                    elif value.startswith(('Extracting','Installing collected','BTC checkpoint','Engine status')):
                        with LOCK:t['progress']=None
            except (ValueError,KeyError):pass
        prompt='yesno' if tail.endswith('[y/N] ') else 'enter' if tail.endswith('press Enter.') else None
        if prompt:
            append(t,buf);buf='';last=time.monotonic()
            with LOCK:t['prompt']=prompt;t['question']=line.strip()[-500:] or tail.strip()[-500:];t['progress']=None
        if ch in '\n?' or len(buf)>=240 or ch==' ' and ('[y/N]' in buf or 'press Enter' in buf or 'Choose [' in buf) or time.monotonic()-last>.15:
            append(t,buf);buf='';last=time.monotonic()
    if buf:append(t,buf)
    code=p.wait();t['process']=None;t['prompt']=None
    if code:raise RuntimeError('Setup exited with code '+str(code))
    _sonic_list.cache_clear();return capabilities()

def delete(engine):
    # Preserve official installer/system-wide plugins; delete only local app files.
    if not engine_storage.deletion_allowed(external_engines.ENGINES):raise ValueError('Reused engine folder is protected from deletion. Remove files manually if needed.')
    names=[engine] if engine in ('btc','mid','ultra') else ['sonic-annotator','chordino','qm-vamp','vamp-pack']
    for n in names:
        p=external_engines.ENGINES/n
        if p.exists():
            if p.is_symlink() or (hasattr(p,'is_junction') and p.is_junction()):raise ValueError('Linked engine folder; refusing deletion')
            # Windows rmtree does not traverse directory junctions. Reject root redirects above.
            shutil.rmtree(p)
        p.mkdir(parents=True,exist_ok=True)
    _sonic_list.cache_clear();return capabilities()

def work(t,action,engine):
    try:
        append(t,'['+action+'] '+str(engine or '')+'\n')
        if action=='install':r=run_setup(t,['--youtube'] if engine=='youtube' else ['--install-mid'] if engine=='mid' else ['--mode',{'vamp':'1','btc':'2','all':'3'}[engine]])
        elif action=='fix':r=run_setup(t,['--repair-btc'] if engine=='btc' else ['--verify-ai',engine] if engine in ('mid','ultra') else ['--mode','1'])
        elif action=='check':r=run_setup(t,['--check'])
        elif action=='delete':r=delete(engine);append(t,'Removed local engine files only. System Vamp installations were not removed.\n')
        with LOCK:t.update(state='done',result=r)
    except Exception as e:
        append(t,'ERROR: '+str(e)+'\n')
        with LOCK:t.update(state='error',result=None)
