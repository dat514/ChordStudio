"""Dedicated, optional Windows WebView2 process, serving only the local workspace."""
import sys,os,json
from pathlib import Path

def main():
    os.environ['PYWEBVIEW_GUI']='edgechromium'
    import webview
    from webview.platforms import winforms
    if winforms.renderer!='edgechromium':raise RuntimeError('Microsoft WebView2 Runtime unavailable; MSHTML is not supported.')
    root=Path(__file__).resolve().parent
    icon=root/'web'/'favicon.ico'
    info=json.loads((root/'version.json').read_text('utf-8'))
    if os.name=='nt':
        import ctypes
        # Set the explicit AppUserModelID before WinForms creates its HWND.
        try:ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('dat514.ChordStudio.Desktop')
        except Exception as e:print('App identity:',e,flush=True)
    url='http://127.0.0.1:8765/'
    profile=Path(sys.argv[1]);profile.mkdir(parents=True,exist_ok=True)
    webview.settings['ALLOW_DOWNLOADS']=True
    webview.settings['OPEN_EXTERNAL_LINKS_IN_BROWSER']=True
    window=webview.create_window('ChordStudio '+info['version']+(' TEST' if info.get('channel')=='test' else ''),url,width=1500,height=900,min_size=(850,600),background_color='#222629')
    ready=Path(sys.argv[2])
    def loaded():
        try:
            if window.evaluate_js("Boolean(document.getElementById('navAnalysis'))"):
                ready.write_text('ready',encoding='utf-8')
        except Exception as e:print('WebView2 load check:',e,flush=True)
    window.events.loaded+=loaded
    webview.start(gui='edgechromium',debug=False,private_mode=False,storage_path=str(profile),icon=str(icon))
if __name__=='__main__':main()
