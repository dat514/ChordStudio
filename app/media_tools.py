"""Optional local YouTube import and app-owned media storage helpers.
Only use downloads for content the user is permitted to save. No cookies, login,
DRM bypass, generic URLs, or external command arguments from untrusted inputs.
"""
import importlib.util, re, os, shutil, subprocess, time, threading, tempfile, json, wave
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ID=re.compile(r'[A-Za-z0-9_-]{11}\Z')
VIDEO_EXT={'.mp4','.webm','.mov','.mkv'}
AUDIO_EXT={'.m4a','.aac','.mp3','.opus','.ogg','.webm','.wav','.flac'}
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

def playlist_link(text):
    try:
        u=urlparse(str(text).strip());host=u.hostname
        return u.scheme in ('http','https') and host in ('www.youtube.com','youtube.com','m.youtube.com','music.youtube.com','youtu.be') and (u.path.rstrip('/')=='/playlist' or 'list' in parse_qs(u.query,keep_blank_values=True))
    except ValueError:return False

def url_for(vid):
    if not ID.fullmatch(str(vid)):raise ValueError('Invalid YouTube video ID')
    return 'https://www.youtube.com/watch?v='+vid

def ready():return importlib.util.find_spec('yt_dlp') is not None

def deno_path():
    root=Path(os.environ.get('CHORDSTUDIO_HOME',Path(__file__).resolve().parent))
    return root/'runtime'/'youtube'/'deno.exe'

@lru_cache(maxsize=8)
def _supported_runtime(exe,kind,stamp):
    try:
        p=subprocess.run([exe,'--version'],capture_output=True,text=True,timeout=8,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));m=re.search(r'(?:deno\s+|v)(\d+)\.(\d+)',p.stdout)
        return p.returncode==0 and m is not None and tuple(map(int,m.groups()))>=((2,3) if kind=='deno' else (22,0))
    except (OSError,subprocess.SubprocessError):return False

def js_runtimes():
    deno=deno_path();d=str(deno) if deno.is_file() else shutil.which('deno')
    node=shutil.which('node')
    for kind,exe in (('deno',d),('node',node)):
        if exe:
            try:
                if _supported_runtime(exe,kind,Path(exe).stat().st_mtime_ns):return {kind:{'path':exe}}
            except OSError:pass
    return {}

def _ydl(opts):
    if not ready():raise ValueError('YouTube helper is not installed. Install it in Settings first.')
    from yt_dlp import YoutubeDL
    return YoutubeDL({'quiet':True,'no_warnings':False,'js_runtimes':js_runtimes(),'socket_timeout':25,'retries':2,'noplaylist':True,'cachedir':False,'extractor_retries':1,**opts})

def search(query,limit=20):
    query=str(query or '').strip()
    if not 1<=len(query)<=250:raise ValueError('Enter a video title or YouTube URL.')
    if playlist_link(query):raise ValueError('Link playlist YouTube: ChordStudio chỉ phân tích từng video. Mở video riêng hoặc chọn Chỉ phân tích video này.')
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

def download_video(vid,d,progress,ffmpeg_path=None):
    url=url_for(vid)
    def match(info,*,incomplete=False):
        if info.get('is_live') or info.get('live_status') in ('is_live','is_upcoming'):return 'Live streams are not supported.'
        dur=info.get('duration')
        if dur is not None and dur>1800:return 'Video exceeds the 30-minute limit.'
    def download_one(selector,stem,lo,hi,budget):
        def hook(info):
            if info.get('status')=='downloading':
                done=info.get('downloaded_bytes',0);total=info.get('total_bytes') or info.get('total_bytes_estimate') or 0
                if done>budget:raise ValueError('Media exceeds 300 MB.')
                pct=int(lo+(hi-lo)*min(1,done/total)) if total else lo
                progress(pct,f"YouTube {stem} - "+(f"{100*min(1,done/total):.1f}% | " if total else '')+f"{done/1048576:.1f} MB"+(f" / {total/1048576:.1f} MB" if total else ''))
            elif info.get('status')=='finished':progress(hi,'YouTube '+stem+' downloaded')
        opts={'format':selector,'outtmpl':str(d/(stem+'.%(ext)s')),'max_filesize':budget,'match_filter':match,'progress_hooks':[hook],'restrictfilenames':True}
        with _ydl(opts) as ydl:info=ydl.extract_info(url,download=True) or {}
        files=[p for p in d.glob(stem+'.*') if p.is_file() and p.suffix.lower() in (VIDEO_EXT|AUDIO_EXT)]
        if len(files)!=1 or not 0<files[0].stat().st_size<=budget:raise ValueError('No complete playable media was downloaded.')
        return info,files[0]
    # Combined progressive video is preferred, but audio-only formats are valid for chord analysis.
    try:info,src=download_one('best[height<=720]/best/bestaudio','download',2,17,MAX_SIZE)
    except Exception as e:
        if '403' in str(e) and ('Forbidden' in str(e) or 'HTTP Error' in str(e)):
            raise ValueError('YouTube từ chối tải (HTTP 403). Hãy cập nhật YouTube helper trong Cài đặt và thử lại. Nếu vẫn lỗi, nhập file audio/video bạn có quyền sử dụng. Không phải lỗi model AI.') from e
        if 'Requested format is not available' not in str(e):raise
        raise ValueError('YouTube returned no usable audio/video format. Update YouTube helper (yt-dlp + EJS + Deno) in Settings, retry, or import an authorized local audio file.') from e
    audio_only=info.get('vcodec')=='none' or src.suffix.lower() not in VIDEO_EXT
    # For adaptive video, fetch a separate video stream and mux locally without requiring ffprobe.
    if audio_only and ffmpeg_path and MAX_SIZE-src.stat().st_size>0:
        try:
            _,video=download_one('bestvideo[height<=720]','picture',17,24,MAX_SIZE-src.stat().st_size)
            merged=d/'merged.mkv'
            cmd=[ffmpeg_path,'-nostdin','-v','error','-y','-i',str(video),'-i',str(src),'-map','0:v:0','-map','1:a:0','-c','copy','-shortest',str(merged)]
            q=subprocess.run(cmd,capture_output=True,timeout=300,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if q.returncode or not merged.is_file() or not 0<merged.stat().st_size<=MAX_SIZE:raise ValueError('Could not mux video and audio')
            src.unlink();video.unlink();src=merged;audio_only=False
        except Exception:
            for p in list(d.glob('picture.*'))+[d/'merged.mkv']:p.unlink(missing_ok=True)
            progress(25,'Video unavailable; continuing with downloaded audio only')
    ext=src.suffix.lower()
    target=d/('source'+ext);src.replace(target)
    progress(25,'YouTube download complete - '+('audio only' if audio_only else 'video and audio'))
    return target,{'name':str(info.get('title') or vid)[:180],'filename':str(info.get('title') or vid)[:170]+target.suffix,'youtube':vid,'channel':str(info.get('channel') or info.get('uploader') or '')[:150],'audioOnly':audio_only}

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

# Audio-only playback uses a sample-addressable PCM timeline. Keep original and
# export MP3 untouched. Legacy compressed files are converted lazily on first play.
_SYNC_LOCK=threading.RLock()
def sync_audio(d,src,ffmpeg_path):
    src=Path(src);d=Path(d);target=d/'playback.wav';stamp=d/'playback.json'
    if is_link(src) or is_link(target) or is_link(stamp):raise ValueError('Linked media path refused')
    with _SYNC_LOCK:
        st=src.stat();signature={'source':src.name,'size':st.st_size,'mtime':st.st_mtime_ns,'format':1}
        try:
            if json.loads(stamp.read_text('utf-8'))==signature:
                with wave.open(str(target),'rb') as w:
                    if w.getframerate()==44100 and w.getnchannels()==2 and w.getsampwidth()==2 and w.getnframes()>0:return target
        except (OSError,ValueError,EOFError,wave.Error):pass
        if shutil.disk_usage(d).free<16*1024*1024:raise ValueError('Insufficient disk space for synchronized playback cache')
        fd,tmp=tempfile.mkstemp(prefix='playback-',suffix='.wav',dir=d);os.close(fd);tmp=Path(tmp)
        try:
            cmd=[ffmpeg_path,'-nostdin','-v','error','-y','-i',str(src),'-map','0:a:0','-vn','-t','1801','-ac','2','-ar','44100','-c:a','pcm_s16le',str(tmp)]
            proc=subprocess.run(cmd,capture_output=True,timeout=300,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if proc.returncode:raise ValueError('PCM playback preparation failed: '+proc.stderr.decode(errors='replace')[-200:])
            with wave.open(str(tmp),'rb') as w:
                if not 0<w.getnframes()<=1801*44100:raise ValueError('Invalid playback length')
            tmp.replace(target);stamp.write_text(json.dumps(signature),'utf-8');return target
        finally:tmp.unlink(missing_ok=True)

def playback_source(d):
    # Prefer the same original media used by legacy analysis; if it was removed,
    # fall back to the preserved MP3. Never follow links.
    for f in sorted(d.glob('source.*')):
        if f.is_file() and not is_link(f):return f
    f=d/'audio.mp3'
    if f.is_file() and not is_link(f):return f
    raise ValueError('Original audio not available')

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
        key='source' if p.name.startswith('source.') else 'audio' if p.name in ('audio.mp3','playback.wav') else 'video' if p.name=='video.mp4' else 'other'
        result[key]+=p.stat().st_size
    result['total']=sum(result.values());return result

def export_audio(d,dest,name,managed_root,ffmpeg_exe=None):
    """Produce a verified MP3, preserving valid MP3 packets without re-encoding.
    The library cache is read-only; an invalid cache can fall back to original media.
    No success is returned until the destination exists and has been verified.
    """
    from file_picker import local_path, ensure_visible
    if ffmpeg_exe is None:
        from analysis_engine import ffmpeg
        ffmpeg_exe=ffmpeg()
    out=local_path(dest)
    if not out.is_dir():raise ValueError('Choose an existing absolute destination folder.')
    root=managed_root.resolve()
    if out==root or root in out.parents:raise ValueError('Choose a folder outside managed song data so your exported file remains protected.')
    stem=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',str(name)).strip(' .')
    # Strip accidental source extensions, not arbitrary dots in a song title.
    while Path(stem).suffix.lower() in ('.mp3','.gif','.mp4','.wav','.m4a','.flac','.webm','.ogg','.aac'):
        stem=Path(stem).stem.strip(' .')
    stem=stem[:120].rstrip(' .') or 'Song'
    if re.match(r'(?i)^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)',stem):stem='Song_'+stem
    sources=[d/'audio.mp3',*sorted(d.glob('source.*')),d/'video.mp4',d/'playback.wav']
    sources=[p for p in sources if p.is_file() and not is_link(p)]
    if not sources:raise ValueError('No playable audio. Analyze the song first.')
    flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
    def run(args):
        return subprocess.run([ffmpeg_exe,'-nostdin','-v','error','-xerror',*args],capture_output=True,timeout=300,creationflags=flags)
    # Work in a separate temporary directory, then reserve a unique target.
    with tempfile.TemporaryDirectory(prefix='chordstudio-mp3-') as td:
        tmp=Path(td)/'verified.mp3';valid=False
        for source in sources:
            for codec in (['-c:a','copy'],['-c:a','libmp3lame','-b:a','192k','-ar','44100','-ac','2']):
                tmp.unlink(missing_ok=True)
                r=run(['-y','-i',str(source),'-map','0:a:0','-vn','-sn','-dn','-map_metadata','-1',*codec,'-f','mp3',str(tmp)])
                if r.returncode or not tmp.is_file() or tmp.stat().st_size<100:continue
                # Force the MP3 demuxer and decode all frames, catching corrupt or
                # mislabeled images/audio before exporting.
                check=run(['-f','mp3','-i',str(tmp),'-map','0:a:0','-f','null','-'])
                if check.returncode==0:valid=True;break
            if valid:break
        if not valid:raise ValueError('Cannot create a playable MP3 from this song. Re-import the original audio/video.')
        size=tmp.stat().st_size
        for i in range(10000):
            target=out/(stem+('' if i==0 else f' ({i})')+'.mp3')
            try:f=target.open('xb')
            except FileExistsError:continue
            try:
                with f,tmp.open('rb') as inp:
                    shutil.copyfileobj(inp,f);f.flush();os.fsync(f.fileno())
                ensure_visible(target)
                if not target.is_file() or target.stat().st_size!=size:raise OSError('Saved MP3 could not be verified.')
                return str(target)
            except BaseException:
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
