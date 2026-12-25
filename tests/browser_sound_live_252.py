"""Chromium -> real local HTTP server -> ffmpeg/DSP -> pitch editor. No API mocks."""
import os, subprocess, sys, tempfile, time, socket, urllib.request, shutil
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='cs-sound-browser-') as tmp:
    work=Path(tmp);sample=work/'A3 test.wav';invalid=work/'broken.wav'
    t=np.arange(44100)/22050
    write(sample,22050,(.5*np.sin(2*np.pi*220*t)+.12*np.sin(2*np.pi*440*t)).astype(np.float32));invalid.write_bytes(b'not a wav')
    with socket.socket() as s: s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    base=f'http://127.0.0.1:{port}'
    env={**os.environ,'CHORDSTUDIO_HOME':str(work/'home'),'CHORDSTUDIO_DATA':str(work/'home'/'data'),'CHORDSTUDIO_ENGINE_DIR':str(work/'home'/'engines')}
    with (work/'server.log').open('w+') as log:
        proc=subprocess.Popen([sys.executable,str(ROOT/'app'/'server.py'),'--port',str(port),'--no-browser'],env=env,stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                try:
                    with urllib.request.urlopen(base+'/api/library',timeout=1): break
                except OSError:time.sleep(.1)
            else:raise RuntimeError('Real server did not start')
            with sync_playwright() as p:
                b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
                pg=b.new_page(viewport={'width':1440,'height':950}); errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
                pg.goto(base,wait_until='domcontentloaded');pg.locator('#navSound').click()
                pg.locator('#soundMode').select_option('mono');pg.locator('#soundQuality').select_option('dsp')
                with pg.expect_response(lambda r:'/api/sound/analyze' in r.url,timeout=30000) as response:
                    pg.locator('#soundFile').set_input_files(str(sample))
                assert response.value.status==200,response.value.text();r=response.value.json();assert r['events'] and r['root']=='A',r
                expect(pg.locator('#soundStatus')).to_have_attribute('data-state','done',timeout=30000)
                expect(pg.locator('#soundRun')).to_be_enabled();expect(pg.locator('#soundPlay')).to_be_enabled();assert pg.locator('.soundNote').count()>0
                print('PASS choose actual WAV -> live HTTP -> real mono DSP -> displayed notes',flush=True)
                for mode,quality in [('poly','dsp'),('auto','ai')]:
                    pg.locator('#soundMode').select_option(mode);pg.locator('#soundQuality').select_option(quality)
                    with pg.expect_response(lambda r:'/api/sound/analyze' in r.url,timeout=30000) as response:pg.locator('#soundRun').click()
                    assert response.value.status==200; r=response.value.json();assert r['events'];assert r['mode']==mode
                    expect(pg.locator('#soundStatus')).to_have_attribute('data-state','done',timeout=30000);assert pg.locator('.soundNote').count()>0
                    if quality=='ai':assert r['warnings'] and not r['aiUsed']
                    print('PASS real re-analysis',mode,quality,flush=True)
                with pg.expect_response(lambda r:'/api/sound/analyze' in r.url,timeout=30000) as response:pg.locator('#soundFile').set_input_files(str(invalid))
                assert response.value.status==400;expect(pg.locator('#soundStatus')).to_have_attribute('data-state','error',timeout=30000)
                expect(pg.locator('#soundRun')).to_be_enabled();expect(pg.locator('#soundChoose')).to_be_enabled()
                with pg.expect_response(lambda r:'/api/sound/analyze' in r.url,timeout=30000) as response:pg.locator('#soundFile').set_input_files(str(sample))
                assert response.value.status==200;expect(pg.locator('#soundStatus')).to_have_attribute('data-state','done',timeout=30000)
                assert pg.locator('.soundNote').count()>0;assert not errors,errors
                print('PASS malformed audio error, controls recover, valid retry succeeds; no page errors',flush=True)
                b.close()
        finally:
            proc.terminate()
            try:proc.wait(8)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            log.flush();log.seek(0);(ROOT/'tests'/'sound_live_252.log').write_text(log.read())
