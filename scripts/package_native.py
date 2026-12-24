"""Create a per-platform portable preview with a private Python runtime.
Run natively on each OS/architecture, after cargo build. No model weights.
Uses uv's managed standalone Python, not a hard-coded unverified download URL.
"""
import argparse, json, os, platform, plistlib, shutil, subprocess, sys, tarfile, tempfile, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FILES=['native_bridge.py','ai_engines.py','ai_worker.py','sound_analyzer.py','media_tools.py','engine_storage.py','analysis_engine.py','artwork.py','btc_checkpoint.py','btc_runner.py','desktop.py','desktop_services.py','external_engines.py','server.py','setup_engines.py','updater.py','version.json','requirements.txt','requirements-btc.txt','MODEL_SETUP.md']


def run(*cmd,**kw):
    return subprocess.run([str(x) for x in cmd],check=True,**kw)


def capture(*cmd,**kw):
    return subprocess.check_output([str(x) for x in cmd],text=True,**kw).strip()


def python_in(runtime):
    options=[runtime/'python.exe'] if os.name=='nt' else [runtime/'bin/python3',runtime/'bin/python3.12',runtime/'bin/python']
    return next(p for p in options if p.is_file())


def runtime(root):
    py=python_in(root)
    run(py,'-m','ensurepip','--upgrade')
    run(py,'-m','pip','install','--only-binary=:all:','-r',ROOT/'requirements.txt')
    run(py,'-I','-c','import numpy, scipy, imageio_ffmpeg; print("Private Python runtime OK")')
    return py


def package(binary, output):
    arch={'AMD64':'x64','x86_64':'x64','aarch64':'arm64','arm64':'arm64'}.get(platform.machine(),platform.machine())
    kind={'Windows':'Windows','Linux':'Linux','Darwin':'macOS'}[platform.system()]
    stem=f'ChordStudio-Native-preview-{kind}-{arch}'
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='cs-native-package-') as td:
        t=Path(td);stage=t/stem;stage.mkdir()
        if kind=='macOS':
            app=stage/'ChordStudio.app'/'Contents'; location=app/'Resources'; program=app/'MacOS'/'ChordStudio'; program.parent.mkdir(parents=True)
            with (app/'Info.plist').open('wb') as f:plistlib.dump({'CFBundleExecutable':'ChordStudio','CFBundleIdentifier':'io.github.dat514.chordstudio.nativepreview','CFBundleName':'ChordStudio Native Preview','CFBundleDisplayName':'ChordStudio Native Preview','CFBundlePackageType':'APPL','CFBundleShortVersionString':'0.1.0','CFBundleVersion':'1','NSHighResolutionCapable':True},f)
        else:
            location=stage;program=stage/('ChordStudio-Native.exe' if os.name=='nt' else 'ChordStudio')
        location.mkdir(parents=True,exist_ok=True);shutil.copy2(binary,program);program.chmod(program.stat().st_mode|0o111)
        backend=location/'backend';backend.mkdir();dst=location/'runtime'
        for f in FILES:shutil.copy2(ROOT/f,backend/f)
        shutil.copytree(ROOT/'web',backend/'web');(backend/'docs').mkdir();shutil.copy2(ROOT/'docs'/'THIRD_PARTY.md',backend/'docs'/'THIRD_PARTY.md')
        for f in ('NATIVE.md','MODEL_SETUP.md'):shutil.copy2(ROOT/f,stage/f)
        shutil.copy2(ROOT/'docs'/'THIRD_PARTY.md',stage/'THIRD_PARTY.md')
        if (ROOT/'LICENSE').is_file():shutil.copy2(ROOT/'LICENSE',stage/'LICENSE')
        # Dedicated uv installation prevents accidentally using system Python or another architecture.
        env={**os.environ,'UV_PYTHON_INSTALL_DIR':str(t/'uv-python'),'UV_PYTHON_BIN_DIR':str(t/'uv-bin'),'UV_NO_PROGRESS':'1'}
        uv=[sys.executable,'-m','uv']
        run(*uv,'python','install','3.12',env=env)
        src=Path(capture(*uv,'python','find','--managed-python','3.12',env=env))
        base=Path(capture(src,'-I','-c','import sys; print(sys.base_prefix)'))
        shutil.copytree(base,dst,symlinks=(kind!='Windows'))
        py=runtime(dst)
        # Capture exact dependency set for review; keep wheel notices inside runtime.
        (stage/'python-packages.txt').write_text(capture(py,'-m','pip','freeze')+'\n',encoding='utf-8')
        # Relocate the entire package, remove uv's original runtime, then test.
        # This catches absolute runtime links that only worked on the builder.
        program_rel=program.relative_to(stage); backend_rel=backend.relative_to(stage); py_rel=py.relative_to(stage)
        relocated=t/'relocated';relocated.mkdir(); new_stage=relocated/stem;stage.rename(new_stage);stage=new_stage
        program=stage/program_rel;backend=stage/backend_rel;py=stage/py_rel
        shutil.rmtree(t/'uv-python');shutil.rmtree(t/'uv-bin',ignore_errors=True)
        testenv={**os.environ,'CHORDSTUDIO_HOME':str(t/'test-home')}
        for key in ('CHORDSTUDIO_BACKEND','CHORDSTUDIO_PYTHON','CHORDSTUDIO_DATA','CHORDSTUDIO_ENGINE_DIR','PYTHONHOME','PYTHONPATH','FFMPEG','IMAGEIO_FFMPEG_EXE'):
            testenv.pop(key,None)
        # Force bundled runtime discovery, not the build environment.
        run(program,'--self-test',env=testenv,timeout=120)
        run(py,backend/'native_bridge.py','self-test',env=testenv,timeout=120)
        run(py,'-I','-c','import imageio_ffmpeg, subprocess; subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-version"], check=True)',env=testenv,timeout=40)
        if kind=='Windows':
            archive=output/(stem+'.zip')
            with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
                for p in stage.rglob('*'):
                    if p.is_file():z.write(p,Path(stem)/p.relative_to(stage))
        else:
            # tar preserves runtime symlinks and executable bits on macOS/Linux.
            archive=output/(stem+'.tar.gz')
            with tarfile.open(archive,'w:gz',compresslevel=5) as z:z.add(stage,arcname=stem)
        print(archive,archive.stat().st_size,'bytes')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--output',type=Path,default=ROOT/'dist-native');a=p.parse_args();package(a.binary.resolve(),a.output.resolve())
