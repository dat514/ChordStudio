"""Local CLI bridge for GPUI. No listening HTTP port in native mode.
stdout carries one JSON result, stderr carries diagnostics and progress.
All audio/model processing uses the existing ChordStudio engines.
"""
import argparse
import contextlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parent


def user_home():
    if os.environ.get('CHORDSTUDIO_HOME'):
        return Path(os.environ['CHORDSTUDIO_HOME']).expanduser().resolve()
    if sys.platform == 'win32':
        base = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData/Local'))
        old = base / 'ChordStudioLauncher' / 'storage.json'
        try:
            candidate = Path(json.loads(old.read_text('utf-8'))['home'])
            if candidate.is_absolute() and candidate.is_dir():
                return candidate.resolve()
        except (OSError, ValueError, KeyError, TypeError):
            pass
        return base / 'ChordStudio'
    if sys.platform == 'darwin':
        return Path.home() / 'Library/Application Support/ChordStudio'
    return Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share') / 'ChordStudio'


def init():
    home = user_home()
    os.environ.setdefault('CHORDSTUDIO_HOME', str(home))
    os.environ.setdefault('CHORDSTUDIO_DATA', str(home / 'data'))
    home.mkdir(parents=True, exist_ok=True)
    return home


def progress(p, message):
    print('CS_PROGRESS ' + json.dumps({'percent': int(p), 'message': str(message)}, ensure_ascii=False), file=sys.stderr, flush=True)


def read_song(s, sid):
    d = s.folder(sid)
    m = s.meta(d)
    a = s.load(d / 'analysis.json')
    edits = s.load(d / 'edits.json') if (d / 'edits.json').is_file() else {}
    for i, cell in enumerate(a['cells']):
        if str(i) in edits:
            cell['chord'] = edits[str(i)]
    return {'kind': 'song', 'meta': m, 'analysis': a, 'audio': str(d / 'audio.mp3') if (d / 'audio.mp3').is_file() else None}


def library(s):
    rows = []
    for d in s.DATA.iterdir():
        if d.is_dir() and (d / 'meta.json').is_file():
            try:
                row = s.meta(d)
                if row.get('ready') and (d / 'analysis.json').is_file():
                    rows.append(row)
            except (OSError, ValueError, KeyError):
                pass
    return sorted(rows, key=lambda m: m.get('updated', 0), reverse=True)


def checked_audio(s, name, limit):
    src = Path(name).expanduser().resolve(strict=True)
    if not src.is_file() or src.suffix.lower() not in s.EXT or not 0 < src.stat().st_size <= limit:
        raise ValueError('Unsupported media file or size limit exceeded')
    return src


def import_song(s, path, engine, device):
    src = checked_audio(s, path, s.MAX_BYTES)
    opts = s.validate_options({'engine': engine, 'device': device, 'rhythm_engine': 'local'})
    if engine not in ('low', 'mid', 'ultra') or device not in ('cpu','gpu','auto'):
        raise ValueError('Invalid quality or device')
    if engine != 'low' and not s.capabilities().get(engine):
        raise ValueError('Model not verified. Use Classic workspace > Settings to install/verify first.')
    sid = uuid.uuid4().hex
    d = s.DATA / sid
    d.mkdir()
    try:
        shutil.copyfile(src, d / ('source' + src.suffix.lower()))
        s.atomic(d / 'meta.json', {'id': sid, 'name': src.stem, 'filename': src.name, 'ready': False, 'updated': time.time()})
        j = s.enqueue(d, opts)
        last = None
        while True:
            with s.LOCK:
                job = s.JOBS[j].copy()
            now = (job['progress'], job['message'])
            if now != last:
                progress(*now)
                last = now
            if job['state'] == 'done':
                break
            if job['state'] == 'error':
                raise RuntimeError(job['message'])
            time.sleep(.15)
        return read_song(s, sid)
    except BaseException:
        # Only remove the newly generated UUID directory, never the original media.
        shutil.rmtree(d, ignore_errors=True)
        raise


def sound(s, path, mode, output):
    import sound_analyzer as sa
    src = checked_audio(s, path, sa.MAX_UPLOAD)
    dest = Path(output).resolve()
    # Caller creates a fresh private temporary directory for decoded audio.
    if dest.exists() or dest.suffix.lower() != '.wav' or not dest.parent.is_dir():
        raise ValueError('Expected a new WAV output in the session directory')
    progress(10, 'Analyzing pitch / key')
    a = sa.analyze_sample(src, mode)
    progress(80, 'Preparing playback')
    p = subprocess.run([s.ffmpeg(), '-nostdin', '-v', 'error', '-n', '-i', str(src), '-vn', '-t', '120', '-ac', '2', '-ar', '44100', '-c:a', 'pcm_s16le', str(dest)], capture_output=True, timeout=90, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors='replace')[-400:])
    progress(100, 'Ready')
    return {'kind': 'sound', 'name': src.name, 'analysis': a, 'audio': str(dest)}


def classic(s):
    import threading
    import webbrowser
    from http.server import ThreadingHTTPServer
    http = ThreadingHTTPServer(('127.0.0.1', 0), s.Handler)
    url = 'http://127.0.0.1:' + str(http.server_address[1])
    # Use the system browser on all platforms; port is reserved by the server.
    print('Classic workspace:', url, file=sys.stderr, flush=True)
    threading.Timer(.4, lambda: webbrowser.open(url)).start()
    try:
        http.serve_forever()
    finally:
        http.server_close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=('library','song','import','sound','status','export-midi','classic','self-test'))
    p.add_argument('--path'); p.add_argument('--id'); p.add_argument('--output'); p.add_argument('--engine', default='low'); p.add_argument('--device', default='auto'); p.add_argument('--mode', choices=('mono','poly'), default='mono')
    args = p.parse_args()
    init()
    out = sys.stdout
    try:
        with contextlib.redirect_stdout(sys.stderr):
            import server as s
            if args.action == 'library': result = {'kind':'library','songs':library(s),'capabilities':s.capabilities()}
            elif args.action == 'song': result = read_song(s, args.id or '')
            elif args.action == 'import': result = import_song(s,args.path,args.engine,args.device)
            elif args.action == 'sound': result = sound(s,args.path,args.mode,args.output)
            elif args.action == 'status': result = {'kind':'status','home':str(user_home()),'capabilities':s.capabilities()}
            elif args.action == 'export-midi':
                a=read_song(s,args.id or '')['analysis']; target=Path(args.output).expanduser()
                if target.suffix.lower()!='.mid': raise ValueError('Choose a .mid file')
                # No silent overwrite. The native dialog requires a new path.
                with target.open('xb') as f: f.write(s.midi_file(a['cells'],a['bpm'],offset=a['offset'],subdivision=a['subdivision']))
                result={'kind':'export','path':str(target)}
            elif args.action == 'classic': classic(s); result={'kind':'closed'}
            else:
                import numpy, scipy, imageio_ffmpeg
                subprocess.run([s.ffmpeg(),'-version'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=20)
                result={'kind':'self-test','ok':True,'numpy':numpy.__version__,'scipy':scipy.__version__}
        print(json.dumps(result,ensure_ascii=False,allow_nan=False),file=out,flush=True)
    except Exception as exc:
        print(json.dumps({'error':str(exc)},ensure_ascii=False),file=out,flush=True)
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
