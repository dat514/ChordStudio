"""Windows standalone Edge/Chrome app window (no PyWebView dependency)."""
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

def existing():
    try:
        with urllib.request.urlopen(URL+'/api/desktop/status',timeout=2) as r:return json.load(r).get('instance')==hashlib.sha256(str(ROOT).lower().encode()).hexdigest()[:20]
    except Exception:return False

def main():
    parser=argparse.ArgumentParser(); group=parser.add_mutually_exclusive_group();group.add_argument('--window',action='store_true');group.add_argument('--browser',action='store_true');args=parser.parse_args()
    launch=(lambda: webbrowser.open(URL)) if args.browser else open_window
    logs=HOME/'data'/'logs';logs.mkdir(parents=True,exist_ok=True)
    sys.stdout=sys.stderr=open(logs/'desktop.log','a',encoding='utf-8',buffering=1)
    handle=None
    if os.name=='nt':
        import ctypes
        k=ctypes.windll.kernel32;k.CreateMutexW.restype=ctypes.c_void_p
        name='Local\\ChordStudio-'+hashlib.sha256(str(ROOT).lower().encode()).hexdigest()[:20]
        handle=k.CreateMutexW(None,False,name)
        if k.GetLastError()==183:
            if existing():launch()
            else:notify('ChordStudio is starting. Try opening ChordStudio_v2.4.0.exe again after startup.')
            return
    try:
        if existing():
            launch();return
        import server
        from desktop_services import active
        from http.server import ThreadingHTTPServer
        http=ThreadingHTTPServer(('127.0.0.1',8765),server.Handler)
        t=threading.Thread(target=http.serve_forever,daemon=True);t.start()
        try:
            if args.browser:
                launch();print(URL+" - Settings > Quit to stop",flush=True)
                try:
                    while t.is_alive():time.sleep(.5)
                except KeyboardInterrupt:pass
            else:
                p=launch();p.wait()
            # If user closes the window during a setup, allow it to finish; ChordStudio_v2.4.0.exe can reopen.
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
