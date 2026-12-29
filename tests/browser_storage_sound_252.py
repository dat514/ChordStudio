"""Exercise real Python HTTP responses through Chromium's test routing bridge.
The bridge is used because this sandbox's Chromium cannot connect to local sockets.
No analysis or inventory results are mocked."""
import os, tempfile, subprocess, sys, time, socket, urllib.request, urllib.error, shutil, json, base64
from bs4 import BeautifulSoup
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp);home=work/'home';engine=home/'engines'/'pitch'/'basic-pitch';engine.mkdir(parents=True);(engine/'test.dat').write_bytes(b'x'*123456)
    t=np.arange(int(.08*22050))/22050;sample=work/'D# shot.wav';write(sample,22050,(.4*np.sin(2*np.pi*311.127*t)).astype('f'));silent=work/'silence.wav';write(silent,22050,np.zeros(22050,dtype='f'))
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    base=f'http://127.0.0.1:{port}';env={**os.environ,'CHORDSTUDIO_HOME':str(home),'CHORDSTUDIO_DATA':str(home/'data'),'CHORDSTUDIO_ENGINE_DIR':str(home/'engines')}
    with (work/'server.log').open('w+') as log:
        proc=subprocess.Popen([sys.executable,str(ROOT/'app/server.py'),'--port',str(port),'--no-browser'],env=env,stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                try:
                    with urllib.request.urlopen(base+'/api/library',timeout=1):break
                except OSError:time.sleep(.1)
            else:raise RuntimeError('Server did not start')
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':960});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                def proxy(path, method, headers, payload):
                    r=urllib.request.Request(base+path,data=bytes(payload) if method=='POST' else None,headers=headers,method=method)
                    try:response=urllib.request.urlopen(r,timeout=30)
                    except urllib.error.HTTPError as e:response=e
                    with response:return {'status':response.code,'type':response.headers.get('Content-Type','application/json'),'body':response.read().decode('utf-8')}
                page.expose_function('testHTTP',proxy)
                html=BeautifulSoup((ROOT/'app/web/index.html').read_text(),'html.parser')
                for node in html.find_all('script',src=True):
                    node.string=(ROOT/'app/web'/node['src'].split('?')[0]).read_text().replace('</script','<\\/script');del node['src']
                for node in html.find_all('link',rel='stylesheet'):
                    css=html.new_tag('style');css.string=(ROOT/'app/web'/node['href'].split('?')[0]).read_text();node.replace_with(css)
                for node in html.find_all('img',src=True):
                    asset=ROOT/'app/web'/node['src'].split('?')[0]
                    if asset.is_file() and asset.suffix in ('.png','.svg'):
                        node['src']='data:'+('image/png' if asset.suffix=='.png' else 'image/svg+xml')+';base64,'+base64.b64encode(asset.read_bytes()).decode()
                init=html.new_tag('script');init.string="window.fetch=async(path,init={})=>{const body=init.body instanceof Blob?new Uint8Array(await init.body.arrayBuffer()):new TextEncoder().encode(init.body||''); const r=await window.testHTTP(path,init.method||'GET',init.headers||{},Array.from(body));return new Response(r.body,{status:r.status,headers:{'Content-Type':r.type}})}";html.head.insert(0,init)
                page.set_content(str(html));page.locator('#navSound').click();page.locator('#soundQuality').select_option('dsp');page.locator('#soundMode').select_option('auto');page.locator('#soundFile').set_input_files(str(sample));expect(page.locator('#soundStatus')).to_have_attribute('data-state','done',timeout=20000);expect(page.locator('#soundRoot')).to_have_text('D#');assert page.locator('.soundNote').count()>0;assert 'dBFS' in page.locator('#soundMeasurements').inner_text();page.screenshot(path=str(ROOT/'docs/images/sound-metrics-dark.png'));print('PASS short real WAV -> API -> pitch/measurements UI',flush=True)
                page.locator('#soundFile').set_input_files(str(silent));expect(page.locator('#soundStatus')).to_have_attribute('data-state','done',timeout=20000);assert 'dBFS' in page.locator('#soundMeasurements').inner_text();assert page.locator('.soundNote').count()==0;print('PASS silence -> measured stats, no invented key',flush=True)
                page.locator('#soundFile').set_input_files(str(ROOT/'tests/fixtures/pitch_demo.wav'));expect(page.locator('#soundStatus')).to_have_attribute('data-state','done',timeout=20000);expect(page.locator('.soundNote').first).to_be_visible(timeout=10000);page.screenshot(path=str(ROOT/'docs/images/sound-dark.png'));print('PASS real pitch demo WAV -> rendered notes',flush=True)
                page.locator('#desktopSettings').click();page.locator('[data-settings-tab="storage"]').click();expect(page.locator('#csStorageModels')).to_contain_text('Basic Pitch',timeout=20000);expect(page.locator('#csStorageModels')).to_contain_text('123.46 KB');(engine/'test2.dat').write_bytes(b'x'*100000);page.locator('#csRefreshStorage').click();expect(page.locator('#csStorageModels')).to_contain_text('223.46 KB',timeout=20000);assert page.locator('#csStorageBar .csStorageSegment').count()>0;page.screenshot(path=str(ROOT/'docs/images/storage-dark.png'));assert not errors,errors;print('PASS real storage inventory and Refresh updates bytes; no JavaScript errors',flush=True);browser.close()
        finally:
            proc.terminate()
            try:proc.wait(5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
