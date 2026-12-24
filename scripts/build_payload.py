"""Build a single EXE payload; offline runtime is optional and built on Windows."""
import argparse, hashlib, os, shutil, subprocess, tarfile, tempfile, urllib.request, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
URL='https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%2B20261211-x86_64-pc-windows-msvc-install_only_stripped.tar.gz'
SHA256='7e10570ab4d0c7b21560f86ddf8b2214f4192a9ec4428c57b8250adab68755cd'
FILES=['ai_engines.py','ai_worker.py','sound_analyzer.py','media_tools.py','engine_storage.py','analysis_engine.py','artwork.py','btc_checkpoint.py','btc_runner.py','desktop.py','desktop_services.py','external_engines.py','server.py','setup_engines.py','updater.py','version.json','requirements.txt','requirements-btc.txt','docs/GO-LICENSE.txt','docs/THIRD_PARTY.md']

def write_zip(path,files,base):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(files):
            if p.is_file():z.write(p,p.relative_to(base).as_posix())

def main():
    p=argparse.ArgumentParser();p.add_argument('--offline',action='store_true');args=p.parse_args()
    launch=ROOT/'launcher';write_zip(launch/'app_payload.zip',[ROOT/f for f in FILES]+list((ROOT/'web').rglob('*')),ROOT)
    target=launch/'runtime_payload.zip'
    if not args.offline:
        with zipfile.ZipFile(target,'w'):pass
        return
    if os.name!='nt':raise RuntimeError('Build the offline runtime on Windows x64 (see GitHub Actions).')
    with tempfile.TemporaryDirectory(prefix='chordstudio-build-') as td:
        d=Path(td);tar=d/'runtime.tar.gz';print('Downloading pinned portable Python ...',flush=True)
        req=urllib.request.Request(URL,headers={'User-Agent':'ChordStudio build'})
        with urllib.request.urlopen(req,timeout=180) as response,tar.open('wb') as f:shutil.copyfileobj(response,f)
        if hashlib.sha256(tar.read_bytes()).hexdigest()!=SHA256:raise RuntimeError('Runtime SHA-256 mismatch')
        with tarfile.open(tar,'r:gz') as archive:
            if any(not (m.isfile() or m.isdir()) for m in archive.getmembers()):raise RuntimeError('Unexpected non-regular archive member')
            archive.extractall(d,filter='data')
        tar.unlink();py=d/'python'/'python.exe'
        subprocess.run([str(py),'-m','ensurepip','--upgrade'],check=True)
        subprocess.run([str(py),'-m','pip','install','--only-binary=:all:','-r',str(ROOT/'requirements.txt')],check=True)
        subprocess.run([str(py),'-I','-c','import numpy, scipy, imageio_ffmpeg; print("Portable runtime OK")'],check=True)
        # Do not include model weights or external engines. Retain all dependency notices.
        write_zip(target,list((d/'python').rglob('*')),d)
        print('Runtime archive:',target.stat().st_size,'bytes',flush=True)
if __name__=='__main__':main()
