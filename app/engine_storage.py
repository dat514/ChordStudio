"""Engine storage selection. Discovery is bounded, local and does not run files."""
import json
import os
from pathlib import Path
import tempfile
from collections import deque

ROOT = Path(__file__).resolve().parent
NAMES = ('btc', 'chordnet', 'lv-chordia', 'beat-this', 'basic-pitch', 'crepe', 'qm-vamp', 'sonic-annotator', 'vamp-pack')
GROUPS = {'btc':'chords','chordnet':'chords','lv-chordia':'chords','beat-this':'rhythm','basic-pitch':'pitch','crepe':'pitch','qm-vamp':'rhythm','sonic-annotator':'tools','vamp-pack':'tools'}
MARKER = '.chordstudio-engines'
SKIP = {'data', 'apps', 'runtime', 'logs', 'site-packages', 'node_modules', '__pycache__', 'windows', 'system volume information', '$recycle.bin', 'windowsapps'}


def home():
    return Path(os.environ.get('CHORDSTUDIO_HOME', ROOT)).resolve()


def default_root():
    return home() / 'engines'


def config_path():
    return home() / 'data' / 'engine-location.json'


def clean_path(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 4096 or '\0' in value:
        raise ValueError('Enter an absolute folder path.')
    value = os.path.expanduser(os.path.expandvars(value.strip().strip('"')))
    p = Path(value)
    if not p.is_absolute():
        raise ValueError('Use an absolute folder path, e.g. D:\\Models\\ChordStudio-engines.')
    if os.name == 'nt' and (str(p).startswith('\\\\') or not p.drive):
        raise ValueError('Use a local drive folder, not a network/device path.')
    return p.resolve()


def linked(p):
    return p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction())


def engine_dir(root, name):
    """Prefer populated old folders; never move a venv or its verification stamp."""
    root=Path(root);old=root/name
    if name not in GROUPS:return old
    group=root/GROUPS[name];new=group/name
    legacy=root/'mid' if name=='lv-chordia' else old
    for p in (old,group,new,legacy):
        if linked(p) or (p.exists() and not p.is_dir()):raise ValueError('Unsafe engine path: '+str(p))
    if old.is_dir() and any(old.iterdir()):return old
    if new.is_dir() and any(new.iterdir()):return new
    if legacy.is_dir() and any(legacy.iterdir()):return legacy
    return new


def read_config():
    try:
        obj = json.loads(config_path().read_text('utf-8'))
        return {'path': str(clean_path(obj['path'])), 'mode': obj.get('mode', 'reuse')}
    except (OSError, ValueError, TypeError, KeyError):
        return None


def selected_root():
    override = os.environ.get('CHORDSTUDIO_ENGINE_DIR')
    if override:
        return clean_path(override)
    cfg = read_config()
    if cfg and Path(cfg['path']).is_dir():
        return Path(cfg['path'])
    return default_root()


def save_config(path, mode):
    p = config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='engine-location-', suffix='.tmp', dir=p.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump({'path': str(path), 'mode': mode}, f, ensure_ascii=False)
        os.replace(tmp, p)
    finally:
        Path(tmp).unlink(missing_ok=True)


def ensure_subfolders(root):
    root.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        p = engine_dir(root,name)
        if linked(p) or (p.exists() and not p.is_dir()):
            raise ValueError('Engine subfolder is not a regular directory: ' + str(p))
        p.mkdir(parents=True,exist_ok=True)


def evidence(root):
    """Recognize standard ChordStudio engine layout; report files, not READY."""
    out = []
    for name in NAMES:
        folder = engine_dir(root,name)
        if not folder.is_dir() or linked(folder):
            continue
        found = set()
        if name in ('chordnet','lv-chordia','beat-this','basic-pitch','crepe') and (folder/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')).is_file():found.add('Python environment')
        pending = deque([(folder, 0)])
        seen = 0
        while pending and seen < 140:
            p, depth = pending.popleft()
            try:
                with os.scandir(p) as it:
                    for i, item in enumerate(it):
                        if i >= 400:
                            break
                        n = item.name.lower()
                        x = Path(item.path)
                        if item.is_dir(follow_symlinks=False) and not linked(x):
                            if depth < 5 and not n.startswith('.') and n not in SKIP:
                                pending.append((x, depth+1))
                        elif item.is_file(follow_symlinks=False):
                            if name == 'btc':
                                if n == 'btc_model.py': found.add('source')
                                if n == 'btc_model_large_voca.pt' and item.stat().st_size > 100_000: found.add('weights')
                                if n.endswith('.zip') and 'btc' in n: found.add('archive')
                            elif name in ('chordnet','lv-chordia','beat-this','basic-pitch','crepe') and n in ('verified.json','chord_recognition.py','2e1d_model_best.pth','final0.ckpt'): found.add('model files')
                            elif name=='lv-chordia' and n.endswith('.best.sdict'):found.add('weights')
                            elif name == 'sonic-annotator' and n in ('sonic-annotator.exe', 'sonic-annotator'): found.add('host')
                            elif name in ('chordino', 'qm-vamp') and n.endswith(('.dll', '.so', '.dylib')): found.add('plugin')
                            elif n.endswith('.zip') or (name == 'vamp-pack' and n.endswith('.exe')): found.add('archive')
            except OSError:
                pass
            seen += 1
        if found:
            out.append({'engine': name, 'files': sorted(found)})
    return out


def discover(value=None, limit=12):
    """Only inspect selected folder / known nearby app folders; no disk-wide crawl."""
    starts = []
    if value:
        p = clean_path(value)
        if not p.is_dir():
            raise ValueError('Folder does not exist: ' + str(p))
        starts.extend((q, 0) for q in (p, *list(p.parents)[:5]))
        # Search below the selected directory, not below all its ancestors.
        deep = [(p, 0)]
    else:
        roots = [selected_root(), default_root(), home()]
        cfg = read_config()
        if cfg: roots.append(Path(cfg['path']))
        if os.environ.get('LOCALAPPDATA'): roots.append(Path(os.environ['LOCALAPPDATA'])/'ChordStudio')
        if os.environ.get('CHORDSTUDIO_LAUNCHER'): roots.append(Path(os.environ['CHORDSTUDIO_LAUNCHER']).parent)
        starts.extend((p, 0) for p in roots)
        deep = [(p, 0) for p in roots if p != p.parent]
    results, tested = [], set()
    def check(p):
        try:
            p = p.resolve()
            key = os.path.normcase(str(p))
            if key in tested or not p.is_dir(): return
            tested.add(key)
            if not any(engine_dir(p,n).is_dir() for n in NAMES): return
            files = evidence(p)
            if files:
                results.append({'path': str(p), 'components': files, 'managed': (p/MARKER).is_file()})
        except (OSError,ValueError):
            pass
    for p, _ in starts:
        check(p)
        check(p/'engines')
        check(p/'ChordStudio'/'engines')
        if len(results) >= limit: return results[:limit]
    seen = set()
    pending = deque(deep)
    visited = 0
    while pending and visited < 500 and len(results) < limit:
        p, depth = pending.popleft()
        try:
            if linked(p) or not p.is_dir(): continue
            key = os.path.normcase(str(p.resolve()))
            if key in seen: continue
            seen.add(key); visited += 1
            check(p)
            if depth >= 3 or any(engine_dir(p,n).is_dir() for n in NAMES): continue
            with os.scandir(p) as it:
                for i, item in enumerate(it):
                    if i >= 300: break
                    n = item.name.lower(); x = Path(item.path)
                    if not n.startswith('.') and n not in SKIP and item.is_dir(follow_symlinks=False) and not linked(x):
                        pending.append((x, depth+1))
        except (OSError,ValueError):
            continue
    return results[:limit]


def choose(value, mode):
    p = clean_path(value)
    if p in (home()/'data', home()/'runtime', home()/'apps'):
        raise ValueError('Choose a dedicated engine subfolder, not an app data/runtime folder.')
    if mode=='new' and p==home(): p=default_root()
    if mode=='new' and p==p.parent: p=p/'ChordStudio-engines'
    if mode=='reuse' and (p==p.parent or p==home()):
        raise ValueError('Select the detected engine subfolder, not the drive or app root.')
    # Do not allow model folders inside app binaries or song storage.
    if any(q in p.parents for q in (home()/'data', home()/'apps', home()/'runtime')):
        raise ValueError('Choose a folder outside app data, runtime and application files.')
    if mode == 'reuse':
        if not p.is_dir() or not evidence(p):
            raise ValueError('No recognizable engine files at this path. Use Find existing, then select a result.')
    elif mode == 'new':
        if p.exists() and not p.is_dir(): raise ValueError('Path is not a folder.')
        def empty_engine_folder(folder):
            if not folder.exists():return True
            if not folder.is_dir() or linked(folder):return False
            for x in folder.iterdir():
                if not x.is_dir() or linked(x):return False
                if x.name in NAMES and not any(x.iterdir()):continue
                if x.name in GROUPS.values() and all(y.name in GROUPS and GROUPS[y.name]==x.name and y.is_dir() and not linked(y) and not any(y.iterdir()) for y in x.iterdir()):continue
                return False
            return True
        if p.is_dir() and not (p/MARKER).is_file() and not empty_engine_folder(p):
            # A user may choose a populated parent (e.g. D:\Music). Keep all unrelated files untouched.
            if evidence(p):
                raise ValueError('This folder already contains engine files. Choose Find in folder and Reuse.')
            p = p/'ChordStudio-engines'
            if not (p/MARKER).is_file() and not empty_engine_folder(p):
                raise ValueError('The ChordStudio-engines subfolder is not empty. Find existing or choose another folder.')
    else:
        raise ValueError('Unknown storage mode.')
    ensure_subfolders(p)
    with tempfile.NamedTemporaryFile(prefix='.write-test-', dir=p):
        pass
    if mode == 'new': (p/MARKER).write_text('ChordStudio engine storage v1\n', encoding='utf-8')
    save_config(p, mode)
    return p


def deletion_allowed(root):
    # Imported/foreign directories are never recursively deleted by the app.
    return (root/MARKER).is_file() or root == default_root()


def status(root):
    cfg = read_config()
    return {'path': str(root), 'folders': {n:str(engine_dir(root,n)) for n in NAMES}, 'defaultPath': str(default_root()),
            'configured': bool(cfg and Path(cfg['path']) == root),
            'missingSavedPath': cfg['path'] if cfg and not Path(cfg['path']).is_dir() else None,
            'deletionAllowed': deletion_allowed(root)}


def folder_usage(folder):
    """Logical file sizes, not allocated disk blocks. Never follow links/junctions."""
    total=0;count=0;complete=True;present=False
    if linked(folder):return {'bytes':0,'files':0,'complete':False,'present':True}
    if not folder.exists():return {'bytes':0,'files':0,'complete':True,'present':False}
    if not folder.is_dir():return {'bytes':0,'files':0,'complete':False,'present':True}
    pending=[folder]
    while pending:
        p=pending.pop()
        try:
            with os.scandir(p) as items:
                for item in items:
                    present=True;x=Path(item.path)
                    try:
                        if linked(x):continue
                        if item.is_dir(follow_symlinks=False):pending.append(x)
                        elif item.is_file(follow_symlinks=False):total+=item.stat(follow_symlinks=False).st_size;count+=1
                    except OSError:complete=False
        except OSError:complete=False
    return {'bytes':total,'files':count,'complete':complete,'present':present}


def model_usage(root):
    models={name:folder_usage(engine_dir(root,name)) for name in ('btc','chordnet','lv-chordia','beat-this','basic-pitch','crepe')}
    parts={name:folder_usage(engine_dir(root,name)) for name in ('qm-vamp','sonic-annotator','vamp-pack')}
    vamp={'bytes':sum(v['bytes'] for v in parts.values()),'files':sum(v['files'] for v in parts.values()),'complete':all(v['complete'] for v in parts.values()),'present':any(v['present'] for v in parts.values()),'parts':parts}
    retired=folder_usage(root/'ultra')
    return {'path':str(root),'models':models,'tools':{'vamp':vamp},'modelBytes':sum(v['bytes'] for v in models.values()),'totalBytes':sum(v['bytes'] for v in models.values())+vamp['bytes'],'complete':all(v['complete'] for v in models.values()) and vamp['complete'],'retiredUltra':{**retired,'path':str(root/'ultra'),'deletionAllowed':deletion_allowed(root) and not linked(root/'ultra')}}
