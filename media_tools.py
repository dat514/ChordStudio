"""Optional local YouTube import and app-owned media storage helpers.
Only use downloads for content the user is permitted to save. No cookies, login,
DRM bypass, generic URLs, or external command arguments from untrusted inputs.
"""
import importlib.util, re, os, shutil, subprocess, time
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ID=re.compile(r'[A-Za-z0-9_-]{11}\Z')
VIDEO_EXT={'.mp4','.webm','.mov','.mkv'}
MAX_SIZE=300*1024*1024

def video_id(text):
    if ID.fullmatch(text):return text
    u=urlparse(text)
    if u.scheme not in ('http','https') or u.username or u.password:return None
    if u.hostname in ('www.youtube.com','youtube.com','m.youtube.com','music.youtube.com'):
        candidate=(parse_qs(u.query).get('v') or [''])[0] if u.path=='/watch' else u.path.split('/')[2] if re.match(r'^/(shorts|live|embed)/[^/]+',u.path) else ''
    elif u.hostname=='youtu.be':candidate=u.path.strip('/')
    else:return None
    return candidate if ID.fullmatch(candidate) else None

def url_for(vid):
    if not ID.fullmatch(str(vid)):raise ValueError('Invalid YouTube video ID')
    return 'https://www.youtube.com/watch?v='+vid

def ready():return importlib.util.find_spec('yt_dlp') is not None

def _ydl(opts):
    if not ready():raise ValueError('YouTube helper is not installed. Install it in Settings first.')
    from yt_dlp import YoutubeDL
    return YoutubeDL({'quiet':True,'no_warnings':True,'socket_timeout':25,'retries':2,'noplaylist':True,'cachedir':False,'extractor_retries':1,**opts})

def search(query,limit=20):
    query=str(query or '').strip()
    if not 1<=len(query)<=250:raise ValueError('Enter a video title or YouTube URL.')
    vid=video_id(query)
    if not vid and '://' in query:raise ValueError('Only YouTube video links are supported.')
    limit=min(60,max(1,int(limit)))
    with _ydl({'extract_flat':not bool(vid),'playlistend':limit,'skip_download':True,'ignoreerrors':not bool(vid)}) as ydl:
        info=ydl.extract_info(url_for(vid) if vid else f'ytsearch{limit}:{query}',download=False) or {}
    entries=info.get('entries') if 'entries' in info else [info]
    results=[];seen=set()
    for e in entries or []:
        if not e:continue
        v=e.get('id','')
        if not ID.fullmatch(str(v)) or v in seen:continue
        seen.add(v)
        results.append({'id':v,'title':str(e.get('title') or v)[:250],'channel':str(e.get('channel') or e.get('uploader') or '')[:120],'duration':e.get('duration'),'live':bool(e.get('is_live') or e.get('live_status') in ('is_live','is_upcoming')),'thumbnail':f'https://i.ytimg.com/vi/{v}/mqdefault.jpg','url':url_for(v)})
    return results

def download_video(vid,d,progress):
    url=url_for(vid)
    def match(info,*,incomplete=False):
        if info.get('is_live') or info.get('live_status') in ('is_live','is_upcoming'):return 'Live streams are not supported.'
        dur=info.get('duration')
        if dur is not None and dur>1800:return 'Video exceeds the 30-minute limit.'
    def hook(info):
        if info.get('status')=='downloading':
            done=info.get('downloaded_bytes',0);total=info.get('total_bytes') or info.get('total_bytes_estimate') or 0
            if done>MAX_SIZE:raise ValueError('Video exceeds 300 MB.')
            pct=int(2+23*min(1,done/total)) if total else 2
            progress(pct,f"YouTube · {done/1048576:.1f} MB"+(f" / {total/1048576:.1f} MB" if total else ''))
        elif info.get('status')=='finished':progress(25,'YouTube download complete · preparing video')
    # Single progressive format: no separate audio/video downloads or FFprobe dependency.
    opts={'format':'best[ext=mp4][height<=720]/best[height<=720]/best','outtmpl':str(d/'download.%(ext)s'),'max_filesize':MAX_SIZE,'match_filter':match,'progress_hooks':[hook],'restrictfilenames':True}
    with _ydl(opts) as ydl:
        info=ydl.extract_info(url,download=True) or {}
    files=[p for p in d.glob('download.*') if p.is_file() and p.suffix.lower() in VIDEO_EXT]
    if len(files)!=1:raise ValueError('No playable video was downloaded. YouTube may restrict the selected video.')
    src=files[0];target=d/('source'+src.suffix.lower());src.replace(target)
    return target,{'name':str(info.get('title') or vid)[:180],'filename':str(info.get('title') or vid)[:170]+target.suffix,'youtube':vid,'channel':str(info.get('channel') or info.get('uploader') or '')[:150]}

def prepare_video(src,d,ffmpeg_path):
    if src.suffix.lower() not in VIDEO_EXT:return None
    target=d/'video.mp4'
    if target.is_file() and target.stat().st_size:return target
    tmp=d/'video.tmp.mp4'
    cmd=[ffmpeg_path,'-nostdin','-v','error','-y','-i',str(src),'-map','0:v:0','-map','0:a:0','-t','1801','-vf',"scale=w='min(1280,iw)':h=-2:force_original_aspect_ratio=decrease",'-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp)]
    try:
        p=subprocess.run(cmd,capture_output=True,timeout=900,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if p.returncode or not tmp.exists():return None
        tmp.replace(target);return target
    finally:tmp.unlink(missing_ok=True)

def is_link(p):return p.is_symlink() or bool(getattr(p,'is_junction',lambda:False)())
def owned_folder(root,sid):
    if not re.fullmatch(r'[a-f0-9]{32}',str(sid)):raise ValueError('Invalid song ID')
    d=root/sid
    if not d.is_dir() or is_link(d) or d.resolve().parent!=root.resolve():raise ValueError('Not an app-owned song folder')
    return d

def sizes(d):
    result={'source':0,'audio':0,'video':0,'other':0}
    for p in d.iterdir():
        if not p.is_file() or is_link(p):continue
        key='source' if p.name.startswith('source.') else 'audio' if p.name=='audio.mp3' else 'video' if p.name=='video.mp4' else 'other'
        result[key]+=p.stat().st_size
    result['total']=sum(result.values());return result

def export_audio(d,dest,name,managed_root):
    source=d/'audio.mp3'
    if not source.is_file() or is_link(source):raise ValueError('No prepared MP3. Analyze the song first.')
    out=Path(os.path.expandvars(os.path.expanduser(str(dest).strip().strip('"'))))
    if not out.is_absolute() or not out.is_dir():raise ValueError('Choose an existing absolute destination folder.')
    out=out.resolve();root=managed_root.resolve()
    if out==root or root in out.parents:raise ValueError('Choose a folder outside managed song data so your exported file remains protected.')
    stem=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',str(name)).strip(' .')[:120] or 'Song'
    if re.fullmatch(r'(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])',stem):stem='Song_'+stem
    for i in range(10000):
        target=out/(stem+('' if i==0 else f' ({i})')+'.mp3')
        try:
            with target.open('xb') as f,source.open('rb') as inp:shutil.copyfileobj(inp,f)
            return str(target)
        except FileExistsError:continue
        except Exception:
            target.unlink(missing_ok=True);raise
    raise ValueError('Too many files with the same name')

def remove_song(root,sid,mode):
    d=owned_folder(root,sid)
    if mode=='video':
        p=d/'video.mp4'
        if is_link(p):raise ValueError('Linked file; refusing removal')
        p.unlink(missing_ok=True);return
    if mode!='all':raise ValueError('Invalid cleanup operation')
    # Only app-owned entries. Refuse linked folders/files; never follow them.
    for p in d.rglob('*'):
        if is_link(p):raise ValueError('Linked data; refusing cleanup')
    shutil.rmtree(d)
