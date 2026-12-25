"""Real compressed-media seek test with independent known per-bar tones.
The app's scripts run in Chromium; transport is a local data URI (network blocked).
"""
import base64,json,math,struct,subprocess,tempfile,wave
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app'/'web'
html=BeautifulSoup((root/'index.html').read_text(),'html.parser')
for s in html.find_all('script',src=True):
 s.string=(root/s['src'].split('?')[0]).read_text().replace('</script','<\\/script');del s['src']
for link in html.find_all('link',rel='stylesheet'):
 css=html.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
mock=html.new_tag('script');mock.string='window.fixtures={library:[],"desktop/status":{version:"2.4.6",prefs:{}},"desktop/preferences":{}};window.fetch=async u=>new Response(JSON.stringify(fixtures[String(u).split("/api/").pop()]||{}),{headers:{"Content-Type":"application/json"}});';html.head.insert(0,mock)
with tempfile.TemporaryDirectory() as tmp:
 tmp=Path(tmp);wav=tmp/'tones.wav';freqs=[220,330,440,550,660,770,880,990];duration=16;rate=44100
 with wave.open(str(wav),'wb') as w:
  w.setparams((1,2,rate,0,'NONE','not compressed'))
  for f in freqs:w.writeframes(b''.join(struct.pack('<h',int(8000*math.sin(2*math.pi*f*j/rate)*(.55+.4*math.sin(j/rate*math.pi*3)))) for j in range(rate*2)))
 mp3=tmp/'tones.mp3';mp4=tmp/'tones.mp4'
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-codec:a','libmp3lame','-q:a','2',str(mp3)],check=True)
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i','color=c=0x28313a:s=320x180:r=25','-i',str(wav),'-t','16','-c:v','libx264','-g','100','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(mp4)],check=True)
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'],headless=True);page=b.new_page(viewport={'width':1440,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
  page.set_content(str(html));page.wait_for_timeout(200)
  page.evaluate('''()=>{const c=getCtx();window.toneAnalyser=c.createAnalyser();toneAnalyser.fftSize=8192;toneAnalyser.smoothingTimeConstant=0;const s=c.createMediaElementSource(audio);s.connect(toneAnalyser);toneAnalyser.connect(c.destination);window.detectTone=()=>{const a=new Float32Array(toneAnalyser.frequencyBinCount);toneAnalyser.getFloatFrequencyData(a);let k=1;for(let i=2;i<a.length;i++)if(a[i]>a[k])k=i;return k*c.sampleRate/toneAnalyser.fftSize}}''')
  for kind,path,mime,video in [('VBR MP3',mp3,'audio/mpeg',False),('MP4/AAC',mp4,'video/mp4',True)]:
   page.evaluate('''video=>{const cells=Array.from({length:32},(_,j)=>({start:j*.5,end:(j+1)*.5,chord:['A','E','F#m','D'][Math.floor(j/4)%4],confidence:.9,beat:j,bar:Math.floor(j/4)+1,beatInBar:j%4+1,downbeat:j%4===0}));fixtures['song/codec']={meta:{id:'codec',name:'Codec test',filename:'codec',ready:true,video,cover:false,bytes:1024},analysis:{cells,duration:16,bpm:120,offset:0,meter:4,subdivision:1,downbeat:0,tempoCandidates:[120],key:{name:'A major',relative:'F# minor'},engine:'Test fixture',options:{},sections:[{startCell:0,label:'Intro 1'}],waveform:[.3]},edits:{}}}''',video)
   page.evaluate('()=>loadSong("codec")');page.evaluate('u=>{audio.src=u;audio.load();$("countIn").checked=false;$("metroVol").value=0;$("chordVol").value=0}',f'data:{mime};base64,'+base64.b64encode(path.read_bytes()).decode());page.wait_for_function('audio.readyState>=2',timeout=8000);page.evaluate('()=>setSyncOffset(0)')
   for bar in [6,1,7,0,4,2,5,3]:
    page.evaluate('i=>{seekCell((i+8)%data.cells.length);seekCell((i+16)%data.cells.length);seekCell(i);play(false)}',bar*4+1)
    page.wait_for_function('!pendingSeek&&!audio.seeking&&!audio.paused',timeout=10000);page.wait_for_timeout(300)
    actual=page.evaluate('()=>({freq:detectTone(),time:audio.currentTime,cell:active,shown:$("currentChord").textContent})')
    assert abs(actual['freq']-freqs[bar])<20,(kind,bar,actual)
    assert int(actual['time']//2)==bar and actual['cell']//4==bar,(kind,bar,actual)
   print('PASS',kind,'8 independent decoded-frequency/score checks',flush=True);page.evaluate('()=>pause()')
  assert not errs,errs;b.close()
