"""Local, in-app file and folder chooser. No shell commands from user input."""
import os
import json
import base64
import re
import stat
import subprocess
from pathlib import Path

MEDIA_EXT={'.mp3','.wav','.flac','.ogg','.m4a','.aac','.mp4','.webm','.opus','.aiff','.wma','.mov','.mkv'}
MAX_MEDIA=300*1024*1024
VIDEO_EXT={'.mp4','.webm','.mov','.mkv'}
AUDIO_EXT=MEDIA_EXT-VIDEO_EXT


def file_extensions(mode, file_type=None):
    # Folder selection can preview matching files, but never selects a file.
    if mode not in ('folder','media'):raise ValueError('Unsupported selection mode.')
    kind=file_type if file_type is not None else ('media' if mode=='media' else 'folders')
    filters={'folders':set(),'media':MEDIA_EXT,'audio':AUDIO_EXT,'video':VIDEO_EXT,
             **{ext[1:]:{ext} for ext in MEDIA_EXT}}
    if mode=='folder' and kind=='all':return None
    if not isinstance(kind,str) or kind not in filters or (mode=='media' and kind=='folders'):
        raise ValueError('Unsupported file type filter.')
    return filters[kind]


# Read the same local filesystem folder items Explorer exposes in Quick Access.
# The namespace can also contain frequent folders; no pin/unpin actions are used.
# Run a fixed script, without interpolating user paths, in a hidden subprocess.
_QUICK_ACCESS_SCRIPT=r'''
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$shell = New-Object -ComObject Shell.Application
$rows = @()
$found = $false
foreach ($id in @('shell:::{679F85CB-0220-4080-B29B-5540CC05AAB6}', 'shell:::{F874310E-B6B7-47DC-BC84-B9E6B38F5903}')) {
    try {
        $ns = $shell.NameSpace($id)
        if ($null -eq $ns) { continue }
        $found = $true
        foreach ($item in $ns.Items()) {
            try {
                if ($item.IsFolder -and $item.IsFileSystem) {
                    $rows += [PSCustomObject]@{name=[string]$item.Name; path=[string]$item.Path}
                }
            } catch {}
        }
        if ($rows.Count -gt 0) { break }
    } catch {}
}
if (-not $found) { throw 'Quick Access namespace unavailable' }
ConvertTo-Json -InputObject @($rows) -Compress -Depth 3
'''


def normalize_quick_access(rows):
    # Preserve Explorer's order and labels; ignore virtual, remote, malformed and
    # duplicate items. Do not resolve or probe a pinned drive until navigation.
    from pathlib import PureWindowsPath
    if isinstance(rows,dict):rows=[rows]
    if not isinstance(rows,list):raise ValueError('Invalid Quick Access response.')
    seen=set();result=[]
    for row in rows[:1000]:
        if not isinstance(row,dict):continue
        raw=row.get('path');name=row.get('name')
        if not isinstance(raw,str) or not raw or len(raw)>4096 or '\0' in raw:continue
        p=PureWindowsPath(raw)
        if not p.is_absolute() or not re.fullmatch(r'[A-Za-z]:',p.drive) or ':' in str(p)[2:]:continue
        key=str(p).casefold()
        if key in seen:continue
        seen.add(key)
        result.append({'key':'quick','path':str(p),'name':name.strip()[:300] if isinstance(name,str) and name.strip() else p.name or str(p)})
    return result


def _read_quick_access(exe):
    try:
        encoded=base64.b64encode(_QUICK_ACCESS_SCRIPT.encode('utf-16-le')).decode('ascii')
        r=subprocess.run([str(exe),'-NoLogo','-NoProfile','-NonInteractive','-STA','-EncodedCommand',encoded],
                         capture_output=True,timeout=6,check=True,creationflags=0x08000000)
        return {'state':'ok','items':normalize_quick_access(json.loads(r.stdout.decode('utf-8-sig')))}
    except (OSError,ValueError,subprocess.SubprocessError):
        return {'state':'unavailable','items':[]}


def quick_access():
    if os.name!='nt':return {'state':'unsupported','items':[]}
    exe=Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'/'WindowsPowerShell'/'v1.0'/'powershell.exe'
    return _read_quick_access(exe)



def local_path(value, *, resolve=True):
    if not isinstance(value,str) or not value.strip() or '\0' in value or len(value)>4096:
        raise ValueError('Enter an absolute local path.')
    raw=os.path.expanduser(os.path.expandvars(value.strip().strip('"')))
    p=Path(raw)
    if not p.is_absolute():raise ValueError('Enter an absolute local path.')
    if os.name=='nt' and (str(p).startswith('\\\\') or not re.fullmatch(r'[A-Za-z]:',p.drive) or ':' in str(p)[2:]):
        raise ValueError('Choose a local drive, not a network or device path.')
    if resolve:
        p=p.resolve()
        if os.name=='nt' and (str(p).startswith('\\\\') or not re.fullmatch(r'[A-Za-z]:',p.drive)):
            raise ValueError('Choose a local drive, not a network or device path.')
    return p


def known_folder(key):
    # Windows Known Folders respect redirected/OneDrive Music/Desktop/Downloads.
    if os.name=='nt':
        import ctypes,uuid
        ids={'music':'4BD8D571-6D19-48D3-BE97-422220080E43','downloads':'374DE290-123F-4565-9164-39C4925E467B','desktop':'B4BFCC3A-DB2C-424C-B029-7FE99A87C641','documents':'FDD39AD0-238F-46AF-ADB4-6C85480369C7','pictures':'33E28130-4E1E-4676-835A-98395C3BC3BB','videos':'18989B1D-99B5-455B-841C-AB7C74E4DDFC'}
        if key in ids:
            ptr=ctypes.c_wchar_p()
            guid=(ctypes.c_ubyte*16).from_buffer_copy(uuid.UUID(ids[key]).bytes_le)
            try:
                if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid),0,None,ctypes.byref(ptr))==0 and ptr.value:
                    return local_path(ptr.value)
            except (OSError,ValueError):pass
            finally:
                if ptr:ctypes.windll.ole32.CoTaskMemFree(ptr)
    return Path.home()/key.capitalize()


def places():
    items=[]
    for key in ('desktop','downloads','documents','pictures','music','videos','home'):
        p=Path.home() if key=='home' else known_folder(key)
        try:
            p=local_path(str(p))
            if p.is_dir():items.append({'key':key,'path':str(p)})
        except (OSError,ValueError):pass
    if os.name=='nt':
        import ctypes
        mask=ctypes.windll.kernel32.GetLogicalDrives()
        for i in range(26):
            if mask&(1<<i):
                p=chr(65+i)+':\\'
                if ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(p)) in (2,3,5,6):items.append({'key':'drive','path':p})
    else:items.append({'key':'drive','path':'/'})
    return items


def default_folder():
    for p in (known_folder('music'),known_folder('downloads'),Path.home()):
        try:
            p=local_path(str(p))
            if p.is_dir():return p
        except (OSError,ValueError):pass
    return local_path(str(Path.cwd()))


def list_folder(value='',mode='folder',file_type=None):
    extensions=file_extensions(mode,file_type)
    p=local_path(value) if value else default_folder()
    if not p.is_dir():raise ValueError('Folder does not exist: '+str(p))
    rows=[];truncated=False
    with os.scandir(p) as entries:
        for entry in entries:
            try:
                # No symlink files. For a linked folder, navigation resolves and
                # revalidates the target before listing it.
                if entry.is_dir():typ='folder';size=None
                elif entry.is_file(follow_symlinks=False) and (extensions is None or Path(entry.name).suffix.lower() in extensions):
                    typ='media' if mode=='media' else 'file';size=entry.stat(follow_symlinks=False).st_size
                else:continue
                if len(rows)>=5000:truncated=True;break
                rows.append({'name':entry.name,'path':str(p/entry.name),'kind':typ,'bytes':size,'extension':Path(entry.name).suffix.lower() if typ!='folder' else ''})
            except OSError:continue
    rows.sort(key=lambda x:(x['kind']!='folder',x['name'].casefold()))
    return {'path':str(p),'parent':str(p.parent) if p.parent!=p else None,'places':places(),'entries':rows,'truncated':truncated}


def new_folder(parent,name):
    p=local_path(parent)
    if not p.is_dir():raise ValueError('Select an existing parent folder.')
    if not isinstance(name,str) or not name.strip() or name!=name.strip() or len(name)>120 or name in ('.','..') or name.endswith('.') or re.search(r'[<>:"/\\|?*\x00-\x1f]',name) or re.match(r'(?i)^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)',name):
        raise ValueError('Enter a valid folder name.')
    target=p/name;target.mkdir();return str(target)


def media_path(value):
    raw=local_path(value,resolve=False)
    if raw.is_symlink() or getattr(raw,'is_junction',lambda:False)():raise ValueError('Select the original media file, not a link.')
    p=local_path(value)
    if p.suffix.lower() not in MEDIA_EXT or not p.is_file() or not 0<p.stat().st_size<=MAX_MEDIA:
        raise ValueError('Select a supported audio/video file (maximum 300 MB).')
    return p


def reveal_export(value,select=True):
    raw=local_path(value,resolve=False);p=local_path(value)
    if raw.is_symlink() or p.suffix.lower()!='.mp3' or not p.is_file():raise ValueError('The exported MP3 was moved or removed: '+str(p))
    if os.name!='nt':raise ValueError('Explorer is available on Windows only. Copy the full path instead.')
    if select:
        explorer=str(Path(os.environ.get('SystemRoot',r'C:\Windows'))/'explorer.exe')
        # Only the fixed Explorer executable and its /select switch are used.
        subprocess.Popen(subprocess.list2cmdline([explorer])+' /select,'+subprocess.list2cmdline([str(p)]),executable=explorer)
    else:os.startfile(str(p.parent))
    return {'ok':True,'path':str(p)}


def ensure_visible(path):
    if os.name!='nt':return
    import ctypes
    attrs=getattr(path.stat(),'st_file_attributes',0)
    mask=stat.FILE_ATTRIBUTE_HIDDEN|stat.FILE_ATTRIBUTE_SYSTEM
    if attrs&mask:
        flags=attrs&~mask or stat.FILE_ATTRIBUTE_NORMAL
        if not ctypes.windll.kernel32.SetFileAttributesW(ctypes.c_wchar_p(str(path)),flags):raise OSError('Cannot make exported MP3 visible.')
        if getattr(path.stat(),'st_file_attributes',0)&mask:raise OSError('Exported MP3 is still hidden.')
