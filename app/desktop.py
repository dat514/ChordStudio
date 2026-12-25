"""Windows app shell: optional embedded WebView2, standalone Chromium and browser fallback."""
import os, sys, subprocess, threading, time, shutil, urllib.request, json, webbrowser, argparse, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
HOME=Path(os.environ.get('CHORDSTUDIO_HOME',ROOT))
URL='http://127.0.0.1:8765'

def notify(msg):
    if os.name=='nt':
        import ctypes
        ctypes.windll.user32.MessageBoxW(None,str(msg),'ChordStudio',0x40)
    else:print(msg)

def browser():
    for exe,sub in [('msedge.exe','Microsoft/Edge/Application/msedge.exe'),('chrome.exe','Google/Chrome/Application/chrome.exe')]:
        for env in ('ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA'):
            if os.environ.get(env):
                p=Path(os.environ[env])/sub
                if p.is_file():return str(p)
        if shutil.which(exe):return shutil.which(exe)
    for exe in ('microsoft-edge','google-chrome','chromium','chromium-browser'):
        if shutil.which(exe):return shutil.which(exe)
    raise RuntimeError('Microsoft Edge or Google Chrome is required for the desktop window.')

def open_window():
    profile=HOME/'data'/'desktop-profile';profile.mkdir(parents=True,exist_ok=True)
    return subprocess.Popen([browser(),'--app='+URL,'--user-data-dir='+str(profile),'--window-size=1500,900','--no-first-run','--no-default-browser-check','--disable-background-mode'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

def native_runtime_available():
    if os.name!='nt':return False
    import winreg
    key=r'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}'
    for hive in (winreg.HKEY_LOCAL_MACHINE,winreg.HKEY_CURRENT_USER):
        for view in (winreg.KEY_WOW64_32KEY,winreg.KEY_WOW64_64KEY):
            try:
                with winreg.OpenKey(hive,key,0,winreg.KEY_READ|view) as k:
                    version=str(winreg.QueryValueEx(k,'pv')[0]);
                    if version and version!='0.0.0.0':return True
            except OSError:pass
    return False

def compatible_ui_python():
    """Find an existing CPython 3.12/3.11 x64; never install silently or touch AI envs."""
    probe='import sys; assert sys.version_info[:2] in ((3,12),(3,11)) and sys.maxsize>2**32; print(sys._base_executable)'
    candidates=[[str(Path(sys.executable).with_name('python.exe'))]]
    for base in (os.environ.get('LOCALAPPDATA'),os.environ.get('ProgramFiles')):
        if base:
            for folder in ('Programs/Python/Python312','Python312','Programs/Python/Python311','Python311'):
                exe=Path(base)/folder/'python.exe'
                if exe.is_file():candidates.append([str(exe)])
    for manager in ('py','pymanager'):
        if shutil.which(manager):
            for v in ('3.12','3.11'):
                candidates.append([manager,'-'+v] if manager=='py' else [manager,'exec','-V:'+v])
    # Existing verified engine environments can locate their base Python, read-only.
    try:
        import external_engines as ee
        from engine_storage import engine_dir
        for name in ('btc','chordnet','beat-this'):
            p=engine_dir(ee.ENGINES,name)/'.venv'/'Scripts'/'python.exe'
            if p.is_file():candidates.insert(0,[str(p)])
    except Exception as e:print('UI Python discovery:',e,flush=True)
    for cmd in candidates:
        try:
            p=subprocess.run(cmd+['-c',probe],capture_output=True,text=True,timeout=20,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if p.returncode==0:
                path=Path(p.stdout.strip().splitlines()[-1])
                if path.is_file():return str(path)
        except (OSError,subprocess.SubprocessError,IndexError):pass
    raise RuntimeError('WebView2 requires an existing Python 3.12 or 3.11 x64 environment. Install Python from python.org, or use the standalone window.')

def native_process():
    if not native_runtime_available():raise RuntimeError('WebView2 Runtime is missing. Install it from https://developer.microsoft.com/microsoft-edge/webview2/ or use the standalone window.')
    folder=HOME/'runtime'/'ui-webview-py312';folder.mkdir(parents=True,exist_ok=True)
    py=folder/'Scripts'/'python.exe';flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
    log=HOME/'data'/'logs'/'webview.log';log.parent.mkdir(parents=True,exist_ok=True)
    def run(args,timeout,check=True):
        with log.open('a',encoding='utf-8') as out:
            return subprocess.run(args,check=check,stdout=out,stderr=subprocess.STDOUT,creationflags=flags,timeout=timeout)
    def installed():
        if not py.is_file():return False
        try:return run([str(py),'-c','import sys; assert sys.version_info[:2] in ((3,12),(3,11)); import importlib.metadata as m; assert m.version("pywebview")=="6.2.1"; import webview, clr; from webview.platforms import winforms; assert winforms.renderer=="edgechromium"'],60,False).returncode==0
        except (OSError,subprocess.SubprocessError):return False
    if not installed():
        if not py.is_file():
            base=compatible_ui_python()
            run([base,'-m','venv',str(folder)],180)
        # Keep dependency installation visible and entirely isolated from chord/rhythm models.
        subprocess.run([str(py),'-m','pip','install','--only-binary=:all:','--no-binary=proxy-tools','--log',str(log),'--progress-bar','on','proxy_tools==0.1.0','pywebview==6.2.1','pythonnet==3.2.1'],check=True,creationflags=getattr(subprocess,'CREATE_NEW_CONSOLE',0),timeout=1200)
        if not installed():raise RuntimeError('WebView2 dependency or renderer verification failed. See '+str(log))
    import uuid
    ready=log.parent/('webview-ready-'+uuid.uuid4().hex)
    with log.open('a',encoding='utf-8') as out:
        p=subprocess.Popen([str(py),str(ROOT/'native_view.py'),str(HOME/'data'/'webview-profile'),str(ready)],stdout=out,stderr=subprocess.STDOUT,creationflags=flags)
    try:
        deadline=time.monotonic()+60
        while time.monotonic()<deadline:
            if ready.is_file():return p
            if p.poll() is not None:raise RuntimeError('WebView2 exited before opening ChordStudio (code '+str(p.returncode)+'). See '+str(log))
            time.sleep(.2)
        raise RuntimeError('WebView2 did not finish loading ChordStudio. See '+str(log))
    except Exception:
        if p.poll() is None:
            p.terminate()
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:p.kill();p.wait()
        raise
    finally:ready.unlink(missing_ok=True)

def launch_mode(mode):
    if mode=='browser':return webbrowser.open(URL)
    if mode=='native':
        try:return native_process()
        except Exception as e:
            print('WebView2 setup failed:',e,flush=True)
            notify('Không mở được WebView2 / WebView2 unavailable.\n'+str(e)+'\nMở cửa sổ độc lập thay thế / Opening standalone window.\nLog: data/logs/webview.log')
    return open_window()

def existing():
    try:
        with urllib.request.urlopen(URL+'/api/desktop/status',timeout=2) as r:return json.load(r).get('instance')==hashlib.sha256(str(ROOT).lower().encode()).hexdigest()[:20]
    except Exception:return False

def select_start_mode(explicit_browser=False):
    if explicit_browser:return 'browser'
    from startup_ui import choose
    return choose(HOME)

def reopen_existing(explicit_browser=False):
    mode=select_start_mode(explicit_browser)
    if mode!='exit':launch_mode(mode)

def main():
    parser=argparse.ArgumentParser(); group=parser.add_mutually_exclusive_group();group.add_argument('--window',action='store_true');group.add_argument('--browser',action='store_true');args=parser.parse_args()
    logs=HOME/'data'/'logs';logs.mkdir(parents=True,exist_ok=True)
    sys.stdout=sys.stderr=open(logs/'desktop.log','a',encoding='utf-8',buffering=1)
    handle=None
    if os.name=='nt':
        import ctypes
        k=ctypes.windll.kernel32;k.CreateMutexW.restype=ctypes.c_void_p
        name='Local\\ChordStudio-'+hashlib.sha256(str(ROOT).lower().encode()).hexdigest()[:20]
        handle=k.CreateMutexW(None,False,name)
        if k.GetLastError()==183:
            if existing():reopen_existing(args.browser)
            else:notify('ChordStudio is starting. Try opening ChordStudio EXE again after startup.')
            return
    try:
        if existing():
            reopen_existing(args.browser);return
        mode=select_start_mode(args.browser)
        if mode=='exit':return
        import server
        from desktop_services import active
        from http.server import ThreadingHTTPServer
        http=ThreadingHTTPServer(('127.0.0.1',8765),server.Handler)
        t=threading.Thread(target=http.serve_forever,daemon=True);t.start()
        try:
            if mode=='browser':
                launch_mode(mode);print(URL+" - Settings > Quit to stop",flush=True)
                try:
                    while t.is_alive():time.sleep(.5)
                except KeyboardInterrupt:pass
            else:
                p=launch_mode(mode);code=p.wait()
                if mode=='native' and code:
                    notify('WebView2 failed. Opening the standalone Edge/Chrome app window. See desktop.log for details.')
                    open_window().wait()
            # If user closes the window during a setup, allow it to finish; ChordStudio EXE can reopen.
            while active() or any(v['state'] in ('queued','running') for v in list(server.JOBS.values())):time.sleep(.5)
        finally:
            if t.is_alive():http.shutdown()
            http.server_close()
    except Exception as e:
        import traceback;traceback.print_exc();notify('ChordStudio could not start: '+str(e)+'\nSee data/logs/desktop.log')
    finally:
        if handle:
            k.CloseHandle(ctypes.c_void_p(handle))
if __name__=='__main__':main()
