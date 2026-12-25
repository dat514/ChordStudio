"""Seek actual VBR MP3 and MP4 served through the application's Range endpoint.
Independent ground truth: each 2s bar contains a distinct test frequency.
No model inference, no commercial audio, no external requests.
"""
import json, math, os, struct, subprocess, sys, tempfile, threading, wave, urllib.request, urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp);os.environ['CHORDSTUDIO_HOME']=str(tmp);os.environ['CHORDSTUDIO_DATA']=str(tmp/'data');sys.path.insert(0,str(root/'app'))
    import server
    wav=tmp/'tones.wav';rate=44100;freqs=[220,330,440,550,660,770,880,990];duration=2*len(freqs)
    with wave.open(str(wav),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed'))
        for i,f in enumerate(freqs):
            w.writeframes(b''.join(struct.pack('<h',int(8000*math.sin(2*math.pi*f*j/rate)*(.55+.4*math.sin(j/rate*math.pi*3)))) for j in range(rate*2)))
    ids=['a'*32,'b'*32]
    for i,sid in enumerate(ids):
        d=server.LIBRARY/sid;d.mkdir(parents=True)
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-codec:a','libmp3lame','-q:a','2',str(d/'audio.mp3')],check=True)
        if i:subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i','color=c=0x28313a:s=320x180:r=25','-i',str(wav),'-t',str(duration),'-c:v','libx264','-g','100','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(d/'video.mp4')],check=True)
        cells=[dict(start=j*.5,end=(j+1)*.5,chord=['A','E','F#m','D'][j//4%4],confidence=.9,beat=j,bar=j//4+1,beatInBar=j%4+1,downbeat=j%4==0) for j in range(duration*2)]
        meta=dict(id=sid,name='Test tones '+str(i),filename='test.mp4' if i else 'test.mp3',bpm=120,duration=duration,ready=True,updated=i)
        analysis=dict(cells=cells,duration=duration,bpm=120,offset=0,meter=4,subdivision=1,downbeat=0,tempoCandidates=[120],key={'name':'A major','relative':'F# minor'},engine='Test fixture',options={},sections=[{'startCell':0,'label':'Intro 1'}],waveform=[.3]*200)
        (d/'meta.json').write_text(json.dumps(meta));(d/'analysis.json').write_text(json.dumps(analysis))
    http=ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=http.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'],headless=True);page=b.new_page(viewport={'width':1440,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
            # Chromium is policy-blocked from connecting to localhost in this container.
            # Proxy the real local server responses through Playwright routes. The media decoder still receives original compressed bytes and HTTP Range responses.
            origin='https://chordstudio.test'
            def route_local(route):
                req=route.request;target=f'http://127.0.0.1:{http.server_port}'+req.url[len(origin):]
                headers={k:v for k,v in req.headers.items() if k.lower() in ('range','accept','content-type')}
                try:r=urllib.request.urlopen(urllib.request.Request(target,headers=headers),timeout=10)
                except urllib.error.HTTPError as e:r=e
                with r:
                    payload=r.read();rh={k:v for k,v in r.headers.items() if k.lower() in ('content-type','content-range','accept-ranges','cache-control')}
                    route.fulfill(status=r.status,headers=rh,body=payload)
            page.route(origin+'/**',route_local);page.goto(origin+'/');page.wait_for_function('typeof loadSong==="function"');page.evaluate('()=>{$("countIn").checked=false;$("metroVol").value=0;$("chordVol").value=0;}')
            page.evaluate('''()=>{const c=getCtx();window.toneAnalyser=c.createAnalyser();toneAnalyser.fftSize=8192;const s=c.createMediaElementSource(audio);s.connect(toneAnalyser);toneAnalyser.connect(c.destination);window.detectTone=()=>{const a=new Float32Array(toneAnalyser.frequencyBinCount);toneAnalyser.getFloatFrequencyData(a);let k=1;for(let i=2;i<a.length;i++)if(a[i]>a[k])k=i;return k*c.sampleRate/toneAnalyser.fftSize}}''')
            for sid,kind in zip(ids,['VBR MP3','MP4/AAC']):
                page.evaluate('id=>loadSong(id)',sid);page.wait_for_function('audio.readyState>=2');page.evaluate('()=>setSyncOffset(0)')
                checks=0
                for bar in [6,1,7,0,4,2,5,3]:
                    # Rapid alternation while playing, final click to second beat in target bar.
                    target=bar*4+1
                    page.evaluate('i=>{seekCell((i+8)%data.cells.length);seekCell((i+16)%data.cells.length);seekCell(i);play(false)}',target)
                    page.wait_for_function('!pendingSeek&&!audio.seeking&&!audio.paused',timeout=10000)
                    page.wait_for_timeout(280)
                    actual=page.evaluate('()=>({freq:detectTone(),time:audio.currentTime,cell:active,shown:$("currentChord").textContent,seek:seekTrace.at(-1)})')
                    assert abs(actual['freq']-freqs[bar])<20,(kind,bar,actual)
                    assert int(actual['time']//2)==bar and actual['cell']//4==bar,(kind,bar,actual)
                    checks+=1
                print('PASS',kind,checks,'independent decoded-frequency/score checks',flush=True)
                page.evaluate('()=>pause()')
            assert not errs,errs
            b.close()
    finally:http.shutdown();http.server_close()
