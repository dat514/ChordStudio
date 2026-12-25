"""Explicit setup; the app never downloads or executes installers by itself."""
import argparse,os,sys,subprocess,zipfile,stat,urllib.request,shutil,json,webbrowser,hashlib,time
from pathlib import Path
from pip_compat import install_command
from engine_storage import engine_dir
from external_engines import ROOT,ENGINES,capabilities,btc_source,btc_python,btc_python_usable,_btc_python_probe,sonic_candidates,_sonic_list,_vamp_probe,vamp_status,CHORD,QM
SONIC_URL='https://github.com/sonic-visualiser/sonic-annotator/releases/download/sonic-annotator-1.7/sonic-annotator-1.7-win64.zip'
VAMP_URL='https://github.com/vamp-plugins/vamp-plugin-pack/releases/download/v2.0/Vamp.Plugin.Pack.Installer.2.0.exe'
BTC_URL='https://github.com/jayg996/BTC-ISMIR19/archive/refs/heads/master.zip'

def download(url,path):
    if path.is_file():
        print('Using cached '+path.name,flush=True);return path
    path.parent.mkdir(parents=True,exist_ok=True)
    print('Downloading:',url,flush=True);tmp=path.with_suffix(path.suffix+'.part')
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ChordStudio setup'}),timeout=90) as r,tmp.open('wb') as f:
            total=int(r.headers.get('Content-Length') or 0);done=0;last=0
            print('CS_PROGRESS '+json.dumps({'file':path.name,'done':0,'total':total,'phase':'download'}),flush=True)
            while True:
                chunk=r.read(256*1024)
                if not chunk:break
                f.write(chunk);done+=len(chunk);now=time.monotonic()
                if now-last>.35 or done==total:
                    print('CS_PROGRESS '+json.dumps({'file':path.name,'done':done,'total':total}),flush=True);last=now
            print('CS_PROGRESS '+json.dumps({'file':path.name,'done':done,'total':total}),flush=True)
        if total and done!=total:raise ValueError('Incomplete download: '+path.name)
        tmp.replace(path)
    finally:
        if tmp.exists():tmp.unlink()
    return path

def unzip_safe(path,dst):
    dst=dst.resolve();dst.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist())>750*1024**2:raise ValueError('Archive too large')
        for i in z.infolist():
            target=(dst/i.filename).resolve()
            if dst not in target.parents and target!=dst:raise ValueError('Unsafe ZIP member')
            if stat.S_ISLNK(i.external_attr>>16):raise ValueError('ZIP symlink rejected')
        z.extractall(dst)

def unpack_folder(folder):
    for z in sorted(folder.glob('*.zip')):
        target=folder/z.stem
        if not (target/'.extracted').exists():
            print('Extracting',z.name,flush=True);unzip_safe(z,target);(target/'.extracted').touch()

def check():
    _sonic_list.cache_clear();_vamp_probe.cache_clear();c=capabilities();print('\nEngine status:')
    for n in ('qm','btc','chordnet','lv-chordia','beat','casm','basic-pitch','crepe'):print('  '+n.upper().ljust(10)+('READY' if c[n] else 'NOT READY'))
    for name,target in (('qm',QM),):
        if not c[name]:print(name.upper()+': '+vamp_status(target),flush=True)
    if not c['btc']:print('BTC: install or verify the existing environment.')
    return c

def setup_vamp():
    host=engine_dir(ENGINES,'sonic-annotator');pack=engine_dir(ENGINES,'vamp-pack');pack.mkdir(parents=True,exist_ok=True)
    for folder in (host,engine_dir(ENGINES,'qm-vamp')):unpack_folder(folder)
    if not sonic_candidates():
        download(SONIC_URL,host/'sonic-annotator-1.7-win64.zip');unpack_folder(host)
    c=check()
    if c['qm']:return
    if os.name!='nt':print('Install matching Vamp plugins manually. Windows installer skipped.');return
    print('The official Vamp installer will open. Select QM Vamp Plugins (beat/BPM only).')
    if input('Download/run the official Vamp plugin installer? [y/N] ').strip().lower()!='y':return
    existing=list(pack.glob('*.exe'));installer=existing[0] if existing else download(VAMP_URL,pack/'Vamp.Plugin.Pack.Installer.2.0.exe')
    # Let the user's Windows installer show its own prompts; no silent elevation.
    try:subprocess.run([str(installer)],check=True)
    except OSError as e:
        if getattr(e,'winerror',None)==740:os.startfile(str(installer));input('After the installer closes, press Enter.')
        else:raise
    c=check()
    if not c['qm']:
        print('The pack may install 32-bit plugins; a 64-bit host cannot always load them. Put a matching 32-bit Sonic Annotator ZIP into engines/sonic-annotator, or matching x64 DLLs into qm-vamp. Re-run setup.')

def btc_runtime(engine='BTC'):
    """Use a compatible, separate model Python interpreter."""
    if sys.version_info[:2] in ((3,11),(3,12)) and sys.maxsize > 2**32:
        return [sys.executable]
    if os.name != 'nt':
        for exe in ('python3.12','python3.11'):
            if shutil.which(exe):return [exe]
        raise ValueError(engine+' requires Python 3.11/3.12 x64. Install it alongside your current Python.')
    probe='import sys; assert sys.version_info[:2] in ((3,11),(3,12)) and sys.maxsize > 2**32'
    def find():
        for base in (os.environ.get('LOCALAPPDATA'),os.environ.get('ProgramFiles')):
            if not base:continue
            for folder in ('Programs/Python/Python312','Python312','Programs/Python/Python311','Python311'):
                exe=Path(base)/folder/'python.exe'
                if exe.is_file():
                    try:
                        if subprocess.run([str(exe),'-c',probe],capture_output=True,timeout=30).returncode==0:return [str(exe)]
                    except (OSError,subprocess.SubprocessError):pass
        for manager in ('py','pymanager'):
            if not shutil.which(manager):continue
            for version in ('3.12','3.11'):
                cmd=[manager,'-'+version] if manager=='py' else [manager,'exec','-V:'+version]
                try:
                    if subprocess.run(cmd+['-c',probe],capture_output=True,timeout=30).returncode==0:return cmd
                except (OSError,subprocess.SubprocessError):pass
        return None
    runtime=find()
    if runtime:return runtime
    print('Your current Python is fine for ChordStudio. '+engine+' needs a separate Python 3.12 for its dependencies.')
    if input('Install Python 3.12 alongside your current version? [y/N] ').strip().lower()!='y':
        raise ValueError(engine+' setup skipped. Existing model files are preserved.')
    for manager in ('pymanager','py'):
        if not shutil.which(manager):continue
        try:
            subprocess.run([manager,'install','3.12'],check=True)
        except (OSError,subprocess.SubprocessError):continue
        runtime=find()
        if runtime:return runtime
    raise ValueError('Could not install '+engine+' runtime. Run py install 3.12 manually, then retry setup.')

def setup_btc():
    folder=engine_dir(ENGINES,'btc');folder.mkdir(parents=True,exist_ok=True)
    if not btc_source():unpack_folder(folder)
    if not btc_source():
        print('BTC uses the original authors\' pretrained model. Review https://github.com/jayg996/BTC-ISMIR19 and its terms.')
        if input('Download BTC source + model from the original GitHub repository? [y/N] ').strip().lower()!='y':return
        download(BTC_URL,folder/'BTC-ISMIR19-master.zip');unpack_folder(folder)
    src=btc_source()
    if not src:raise ValueError('BTC source missing: btc_model.py, run_config.yaml and utils/.')
    weight=src/'test'/'btc_model_large_voca.pt'
    if not weight.is_file():
        copy=folder/weight.name
        if copy.is_file():weight.parent.mkdir(exist_ok=True);shutil.copyfile(copy,weight)
        else:raise ValueError('Missing original BTC weight: '+str(weight))
    if weight.stat().st_size<100_000:raise ValueError('Invalid model file (possibly a Git LFS pointer). Download the real .pt from the original repository.')
    print('BTC code runs locally. Only continue if you trust the source you placed in engines/btc.')
    if input('Install CPU PyTorch and run BTC model test? [y/N] ').strip().lower()!='y':return
    if not btc_python_usable():
        venv=folder/'.venv'
        if venv.exists():
            backup=folder/('.venv-old-'+str(time.time_ns()));venv.rename(backup);print('Previous Python environment preserved at',backup,flush=True)
        subprocess.run(btc_runtime()+['-m','venv',str(venv)],check=True)
        _btc_python_probe.cache_clear()
    py=str(btc_python())
    subprocess.run(install_command(py)+['--upgrade','pip'],check=True)
    subprocess.run(install_command(py)+['torch>=2.6,<3','--index-url','https://download.pytorch.org/whl/cpu'],check=True)
    subprocess.run(install_command(py)+['-r',str(ROOT/'requirements-btc.txt')],check=True)
    verify_btc()


def verify_btc():
    folder=engine_dir(ENGINES,'btc'); src=btc_source(); py=btc_python()
    (folder/'verified.json').unlink(missing_ok=True)
    if not src or not py.is_file():
        raise ValueError('BTC source or Python environment missing. Use Settings > BTC AI > Install first.')
    weight=src/'test'/'btc_model_large_voca.pt'
    print('Reusing existing BTC Python and installed packages.',flush=True)
    subprocess.run([str(py),str(ROOT/'btc_runner.py'),'--source',str(src),'--prepare'],check=True)
    subprocess.run([str(py),str(ROOT/'btc_runner.py'),'--source',str(src),'--check'],check=True)
    (folder/'verified.json').write_text(json.dumps({'tested':True,'sha256':hashlib.sha256(weight.read_bytes()).hexdigest(),'source':str(src.relative_to(folder)),'size':weight.stat().st_size,'mtime':weight.stat().st_mtime_ns}),encoding='utf-8')

def setup_youtube():
    import media_tools,re,platform
    print('YouTube helper is optional. Downloads only for videos you are authorized to save.',flush=True)
    if input('Install/update yt-dlp, EJS and portable Deno if needed? [y/N] ').strip().lower()!='y':return
    subprocess.run(install_command(sys.executable)+['--upgrade','pip>=25.1'],check=True)
    subprocess.run(install_command(sys.executable)+['--upgrade','yt-dlp[default]'],check=True)
    if os.name=='nt' and not media_tools.js_runtimes():
        name='deno-aarch64-pc-windows-msvc.zip' if platform.machine().lower() in ('arm64','aarch64') else 'deno-x86_64-pc-windows-msvc.zip'
        folder=media_tools.deno_path().parent;folder.mkdir(parents=True,exist_ok=True)
        req=urllib.request.Request('https://api.github.com/repos/denoland/deno/releases/latest',headers={'User-Agent':'ChordStudio setup','Accept':'application/vnd.github+json'})
        with urllib.request.urlopen(req,timeout=45) as f:release=json.load(f)
        tag=release.get('tag_name','');asset=next((a for a in release.get('assets',[]) if a.get('name')==name),{})
        digest=asset.get('digest','');url='https://github.com/denoland/deno/releases/download/'+tag+'/'+name
        if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+',tag) or not re.fullmatch(r'sha256:[a-fA-F0-9]{64}',digest or ''):raise ValueError('Official Deno release checksum is unavailable; install Deno from deno.com manually.')
        z=download(url,folder/(tag+'-'+name))
        if hashlib.sha256(z.read_bytes()).hexdigest().lower()!=digest.split(':')[1].lower():z.unlink(missing_ok=True);raise ValueError('Deno checksum mismatch; retry setup.')
        with zipfile.ZipFile(z) as archive:
            i=archive.getinfo('deno.exe')
            if i.file_size>300*1024**2:raise ValueError('Deno archive too large')
            tmp=folder/'deno.exe.tmp'
            try:
                with archive.open(i) as f,tmp.open('wb') as out:shutil.copyfileobj(f,out)
                tmp.replace(media_tools.deno_path())
            finally:tmp.unlink(missing_ok=True)
        z.unlink(missing_ok=True)
    print('YouTube helper updated. '+('JavaScript runtime found.' if media_tools.js_runtimes() else 'Install a supported Deno/Node runtime for full support.'),flush=True)

def main():
    os.environ['PIP_PROGRESS_BAR']='on'
    p=argparse.ArgumentParser();p.add_argument('--install-beat-this',action='store_true');p.add_argument('--verify-beat-this',action='store_true');p.add_argument('--check',action='store_true');p.add_argument('--install-chordnet',action='store_true');p.add_argument('--install-lv-chordia',action='store_true');p.add_argument('--verify-ai',choices=('chordnet','lv-chordia'));p.add_argument('--youtube',action='store_true');p.add_argument('--unpack',action='store_true');p.add_argument('--repair-btc',action='store_true');p.add_argument('--mode',choices=('1','2','3','4','0'));p.add_argument('--install-basic-pitch',action='store_true');p.add_argument('--install-crepe',action='store_true');p.add_argument('--verify-pitch',choices=('basic-pitch','crepe'));args=p.parse_args()
    if args.install_basic_pitch or args.install_crepe or args.verify_pitch:
        import sound_ai
        try:
            if args.verify_pitch:sound_ai.verify(ENGINES,args.verify_pitch)
            else:sound_ai.setup(ENGINES,'basic-pitch' if args.install_basic_pitch else 'crepe')
        except Exception as e:
            print('PITCH SETUP ERROR:',e,flush=True);sys.exit(1)
        check();return
    if args.install_beat_this or args.verify_beat_this:
        import rhythm_ai
        try:
            if args.install_beat_this:rhythm_ai.setup(ENGINES)
            else:rhythm_ai.verify(ENGINES)
        except Exception as e:
            print('RHYTHM SETUP ERROR:',e,flush=True);check();sys.exit(1)
        check();return
    if args.install_chordnet or args.install_lv_chordia or args.verify_ai:
        import ai_engines
        try:
            if args.install_chordnet:ai_engines.setup_chordnet(ENGINES)
            elif args.install_lv_chordia:ai_engines.setup_lv_chordia(ENGINES)
            else:
                print('Verify only trusted user-installed model code and checkpoints.')
                if input('Run model inference verification? [y/N] ').strip().lower()=='y':ai_engines.verify(ENGINES,args.verify_ai)
        except Exception as e:
            print('MODEL SETUP ERROR:',e,flush=True);check();sys.exit(1)
        check();return
    if args.youtube:setup_youtube();return
    if args.repair_btc:
        try:verify_btc()
        except Exception as e:
            print('BTC REPAIR ERROR:',e,flush=True);check();sys.exit(1)
        check();return
    if args.check:check();return
    if args.unpack:
        for sub in ('sonic-annotator','chordino','qm-vamp','btc'):unpack_folder(engine_dir(ENGINES,sub))
        check();return
    print('ChordStudio Engine Setup (Python 3.15 app supported; BTC uses separate Python 3.12)\n1 = QM Vamp (beat/BPM)\n2 = BTC AI (CPU)\n3 = Both\n4 = Check only\n0 = Exit')
    mode=args.mode or input('Choose [1/2/3/4/0]: ').strip()
    failed=False
    for enabled,fn in ((mode in ('1','3'),setup_vamp),(mode in ('2','3'),setup_btc)):
        if enabled:
            try:fn()
            except Exception as e:print('SETUP ERROR:',e,flush=True);failed=True
    if mode!='0':check()
    if failed:sys.exit(1)
if __name__=='__main__':main()
