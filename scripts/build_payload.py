"""Build the v2.6.10 application payload for the new Go launcher."""
import argparse, hashlib, json, os, shutil, subprocess, tarfile, tempfile, urllib.request, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
URL = 'https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%2B20261211-x86_64-pc-windows-msvc-install_only_stripped.tar.gz'
SHA256 = '7e10570ab4d0c7b21560f86ddf8b2214f4192a9ec4428c57b8250adab68755cd'
def app_files(root=ROOT):
    return json.loads((root/'scripts/payload-files.json').read_text(encoding='utf-8'))
def source_path(name,root=ROOT):
    return root/name if name.startswith("docs/") else root/"app"/name
def build_app(path, root=ROOT):
    for mirror in ("version.json","requirements.txt","requirements-btc.txt"):
        if (root/mirror).read_bytes()!=source_path(mirror,root).read_bytes():
            raise ValueError("Root compatibility mirror is out of sync: "+mirror)
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name in app_files(root):
            src=source_path(name,root)
            if not src.is_file(): raise FileNotFoundError(src)
            z.write(src,name)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None

def main():
    build_app(ROOT/'launcher'/'app.zip')
    print('Generated launcher/app.zip')
if __name__=='__main__':main()
