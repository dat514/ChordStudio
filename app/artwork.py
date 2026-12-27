"""Embedded art first; optional conservative metadata search, never upload audio."""
from pathlib import Path
import json, re, unicodedata, urllib.request, urllib.parse, subprocess, threading, tempfile, difflib, time, os
from analysis_engine import ffmpeg

UA='ChordStudio/2.0 (https://github.com/dat514/ChordStudio)'
LOCK=threading.Lock(); LAST=0.0

def get(url,limit,hosts):
    req=urllib.request.Request(url,headers={'User-Agent':UA})
    with urllib.request.urlopen(req,timeout=12) as r:
        host=urllib.parse.urlsplit(r.geturl()).hostname or ''
        if not any(host==h or host.endswith('.'+h) for h in hosts):raise ValueError('Unexpected artwork host')
        data=r.read(limit+1)
    if len(data)>limit:raise ValueError('Artwork response too large')
    return data

def normalized(t):return ''.join(c for c in unicodedata.normalize('NFKC',str(t)).casefold() if c.isalnum())
def similarity(a,b):return difflib.SequenceMatcher(None,normalized(a),normalized(b)).ratio()

def tags(src):
    p=subprocess.run([ffmpeg(),'-nostdin','-v','error','-i',str(src),'-f','ffmetadata','-'],capture_output=True,timeout=25,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    out={}
    for line in p.stdout.decode('utf-8','replace').splitlines():
        if '=' in line:
            k,v=line.split('=',1);out[k.lower()]=v[:200]
    return out

def image(src,out,embedded=False):
    args=[ffmpeg(),'-nostdin','-v','error','-y','-i',str(src)]
    if embedded:args+=['-map','0:v:disp:attached_pic']
    args+=['-frames:v','1','-vf','scale=320:320:force_original_aspect_ratio=decrease','-q:v','4','-f','image2',str(out)]
    p=subprocess.run(args,capture_output=True,timeout=25,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    return p.returncode==0 and out.is_file() and out.stat().st_size>20

def search(title,artist,duration):
    global LAST
    q='recording:"'+title.replace('"','').replace('\\','')+'"'
    if artist:q+=' AND artist:"'+artist.replace('"','').replace('\\','')+'"'
    with LOCK:
        time.sleep(max(0,1.05-(time.monotonic()-LAST)))
        try:obj=json.loads(get('https://musicbrainz.org/ws/2/recording?'+urllib.parse.urlencode({'query':q,'fmt':'json','limit':8}),1024*1024,('musicbrainz.org',)))
        finally:LAST=time.monotonic()
    candidates=[]
    for r in obj.get('recordings',[]):
        ts=similarity(title,r.get('title','')); a=' '.join(x.get('name','') for x in r.get('artist-credit',[])); ars=similarity(artist,a) if artist else 0
        length=(r.get('length') or 0)/1000
        diff=abs(length-duration) if length and duration else None
        if ts<.90 or artist and ars<.75 or diff is not None and diff>max(12,duration*.10):continue
        if not artist and (ts!=1 or diff is None or diff>5):continue
        score=ts+.5*ars+(0 if diff is None else max(0,.3-diff/40));candidates.append((score,r,a))
    candidates.sort(key=lambda x:x[0],reverse=True)
    if not candidates:return None
    if not artist and len(candidates)>1 and normalized(candidates[0][2])!=normalized(candidates[1][2]) and candidates[0][0]-candidates[1][0]<.08:return None
    for _,r,a in candidates[:2]:
        for rel in r.get('releases',[])[:3]:
            rid=rel.get('id','')
            if not re.fullmatch('[a-f0-9-]{36}',rid):continue
            try:
                b=get('https://coverartarchive.org/release/'+rid+'/front-250',2*1024*1024,('coverartarchive.org','archive.org'))
                if b.startswith(b'\xff\xd8\xff') or b.startswith(b'\x89PNG\r\n\x1a\n'):return b,{'source':'MusicBrainz / Cover Art Archive','title':r.get('title'),'artist':a,'release':rid}
            except Exception:continue
    return None

def find(d,meta,online=True,force=False):
    d=Path(d); out=d/'cover.jpg'; info=d/'cover.json'; temp=d/'cover.tmp.jpg'
    if out.exists() and not force:return {'status':'ready',**(json.loads(info.read_text('utf-8')) if info.exists() else {})}
    if info.exists() and not force:
        v=json.loads(info.read_text('utf-8'))
        if v.get('online')==online and v.get('status')=='missing':return v
    src=next(d.glob('source.*')); result={'status':'missing','online':online}
    try:
        if image(src,temp,True):result={'status':'ready','source':'Embedded artwork'}
        elif online:
            t=tags(src); title=t.get('title') or meta.get('name','');artist=t.get('artist') or t.get('album_artist','')
            if not t.get('title') and ' - ' in title and not artist:artist,title=title.split(' - ',1)
            title=title.strip()[:180];artist=artist.strip()[:180]
            if title and (found:=search(title,artist,float(meta.get('duration') or 0))):
                b,match=found
                with tempfile.TemporaryDirectory() as tmp:
                    f=Path(tmp)/'cover.img';f.write_bytes(b)
                    if image(f,temp):result={'status':'ready',**match}
        if result['status']=='ready':os.replace(temp,out)
        elif out.exists():return {'status':'ready','source':'Existing cached artwork'}
        info.write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8');return result
    finally:temp.unlink(missing_ok=True)

# Thumbnails are requested only for visible library items or the selected song.
# Limit parallel decoding and serialize access to each cache entry.
_COVER_SLOTS = threading.BoundedSemaphore(2)
_COVER_LOCKS = [threading.Lock() for _ in range(32)]


def cover_candidate(d, meta):
    if not meta.get('ready'):
        return False
    if re.fullmatch(r'[A-Za-z0-9_-]{11}', str(meta.get('youtube', ''))):
        return True
    if (d / 'cover.none').exists():
        return False
    return any(p.suffix.lower() in ('.mp3', '.wav', '.m4a', '.flac', '.ogg')
               and p.is_file() and not p.is_symlink() for p in d.glob('source.*'))


def cache_cover(d, meta):
    """No online metadata lookup for local songs. Never modify the original media."""
    target = d / 'cover.jpg'
    with _COVER_LOCKS[hash(d) % len(_COVER_LOCKS)], _COVER_SLOTS:
        if target.exists() or not cover_candidate(d, meta):
            return
        with tempfile.TemporaryDirectory(dir=d) as staging:
            dest = Path(staging) / 'cover.jpg'
            vid = str(meta.get('youtube', ''))
            if re.fullmatch(r'[A-Za-z0-9_-]{11}', vid):
                data = get('https://i.ytimg.com/vi/' + vid + '/mqdefault.jpg',
                           2 * 1024 * 1024, ('i.ytimg.com',))
                if not data.startswith(b'\xff\xd8\xff'):
                    return
                dest.write_bytes(data)
            else:
                src = next(p for p in d.glob('source.*') if p.is_file() and not p.is_symlink()
                           and p.suffix.lower() in ('.mp3', '.wav', '.m4a', '.flac', '.ogg'))
                # Use the first image stream in audio containers. Older bundled
                # FFmpeg builds do not understand the disp:attached_pic selector.
                cmd = [ffmpeg(), '-nostdin', '-v', 'error', '-y', '-i', str(src),
                       '-map', '0:v:0', '-frames:v', '1', '-vf',
                       'scale=320:320:force_original_aspect_ratio=decrease',
                       '-q:v', '4', str(dest)]
                result = subprocess.run(cmd, capture_output=True, timeout=15,
                                        creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                if result.returncode or not dest.is_file():
                    if b'matches no streams' in result.stderr:
                        (d / 'cover.none').touch()
                    return
            if not target.exists():
                os.replace(dest, target)
