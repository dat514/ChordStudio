"""Build the v2.4.0 application payload for the existing upstream Go launcher."""
import argparse, hashlib, json, os, shutil, subprocess, tarfile, tempfile, urllib.request, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
URL = 'https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%2B20261211-x86_64-pc-windows-msvc-install_only_stripped.tar.gz'
SHA256 = '7e10570ab4d0c7b21560f86ddf8b2214f4192a9ec4428c57b8250adab68755cd'
def app_files(root=ROOT):
    return json.loads((root/'scripts/payload-files.json').read_text(encoding='utf-8'))
def build_app(path, root=ROOT):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name in app_files(root):
            src=root/name
            if not src.is_file(): raise FileNotFoundError(src)
            z.write(src,name)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--offline',action='store_true');args=parser.parse_args()
    launch=ROOT/'launcher';build_app(launch/'app_payload.zip')
    target=launch/'runtime_payload.zip'
    if not args.offline:
        with zipfile.ZipFile(target,'w'): pass
        return
    if os.name!='nt':raise RuntimeError('Offline runtime build requires Windows x64.')
    with tempfile.TemporaryDirectory(prefix='cs-build-') as tmp:
        folder=Path(tmp);archive=folder/'runtime.tar.gz'
        req=urllib.request.Request(URL,headers={'User-Agent':'ChordStudio build'})
        with urllib.request.urlopen(req,timeout=180) as response,archive.open('wb') as f:shutil.copyfileobj(response,f)
        with archive.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
        if digest!=SHA256:raise RuntimeError('Portable Python checksum mismatch')
        with tarfile.open(archive,'r:gz') as tar:
            if any(not (m.isfile() or m.isdir()) for m in tar.getmembers()):raise RuntimeError('Unexpected archive member')
            tar.extractall(folder,filter='data')
        py=folder/'python'/'python.exe'
        subprocess.run([str(py),'-m','ensurepip','--upgrade'],check=True)
        subprocess.run([str(py),'-m','pip','install','--only-binary=:all:','-r',str(ROOT/'requirements.txt')],check=True)
        subprocess.run([str(py),'-I','-c','import numpy, scipy, imageio_ffmpeg; print("Runtime OK")'],check=True)
        with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for src in sorted((folder/'python').rglob('*')):
                if src.is_file():z.write(src,src.relative_to(folder).as_posix())
if __name__=='__main__':main()
