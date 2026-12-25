"""Actual Chromium media-clock regressions, with synthetic chord labels/timestamps.
No downloaded model or Windows inference is required for these UI tests.
"""
import base64, io, json, math, os, struct, wave
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
root=Path(os.environ.get('CS_TEST_WEB',Path(__file__).resolve().parents[1]/'app'/'web'))
html=BeautifulSoup((root/'index.html').read_text(),'html.parser')
for s in html.find_all('script',src=True):
 s.string=(root/s['src'].split('?')[0]).read_text().replace('</script','<\\/script');del s['src']
for link in html.find_all('link',rel='stylesheet'):
 css=html.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
mock=html.new_tag('script');mock.string='window.fixtures={library:[],"desktop/status":{version:"2.4.5",prefs:{}},"desktop/preferences":{},"cover/find":{state:"done",cover:false}};window.fetch=async u=>new Response(JSON.stringify(fixtures[String(u).split("/api/").pop()]||{}),{headers:{"Content-Type":"application/json"}});';html.head.insert(0,mock)
buf=io.BytesIO()
with wave.open(buf,'wb') as w:
 w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(2*math.pi*220*i/16000))) for i in range(16000*32)))
uri='data:audio/wav;base64,'+base64.b64encode(buf.getvalue()).decode()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'],headless=True);page=b.new_page(viewport={'width':1440,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.set_content(str(html));page.wait_for_timeout(200)
 page.evaluate('''()=>{const times=[0];for(let i=1;i<65;i++)times.push(i*60/137+.013456789+Math.sin(i)*.016);const cells=times.slice(0,-1).map((start,i)=>({start,end:times[i+1],bar:1+Math.floor(i/4),beat:i,beatInBar:i%4+1,downbeat:i%4===0,chord:['F#','A#m','B','C#'][Math.floor(i/4)%4],confidence:null}));fixtures['song/test']={meta:{id:'test',name:'Seek test',filename:'test.wav',ready:true,video:false,cover:false,bytes:1024},analysis:{cells,duration:times.at(-1),bpm:137,offset:0,meter:4,subdivision:1,downbeat:0,tempoCandidates:[137],key:{name:'F# major',relative:'D# minor'},engine:'BTC (CPU) + Beat This! final0',options:{engine:'btc',rhythm_engine:'beat'},sections:[{startCell:0,label:'Intro 1'},{startCell:4,label:'Verse 1'}],waveform:Array.from({length:240},(_,i)=>.2+.7*Math.abs(Math.sin(i*.1)))},edits:{}}}''')
 page.evaluate('()=>loadSong("test")');page.evaluate('u=>{audio.src=u;audio.load();$("countIn").checked=false}',uri);page.wait_for_function('audio.readyState>=2');page.evaluate('()=>pause()')
 # The actual click handler must select the requested cell, including fractional
 # timestamp boundaries rounded to microseconds by HTMLMediaElement.currentTime.
 printed=page.evaluate('()=>cellNodes.map(n=>n.textContent)');bad=[]
 for offset in [0,200,-200]:
  page.evaluate('x=>setSyncOffset(x)',offset)
  for i in [4,9,12,17,32,37,48,61,3,7,1,16]:
   res=page.evaluate('''i=>{cellNodes[i].click();pause();return {want:i,actual:active,clock:audio.currentTime,position:scoreTime(),start:data.cells[i].start,shown:$('currentChord').textContent,expected:label(i)}}''',i)
   if res['actual']!=i or res['shown']!=res['expected']:bad.append((offset,res))
   page.wait_for_function('!audio.seeking')
   res2=page.evaluate('''i=>({want:i,actual:active,clock:audio.currentTime,position:scoreTime(),start:data.cells[i].start})''',i)
   if res2['actual']!=i:bad.append((offset,res2))
 print('Fractional-boundary clicks: mismatches',len(bad),'examples',bad[:4],flush=True)
 assert not bad,bad[:4]
 if os.environ.get('CS_BASELINE'):b.close();raise SystemExit
 # Seek input while playing: range event uses latest value, followed by real media events.
 page.evaluate('()=>{setSyncOffset(0);seek(.1);play(false)}');page.wait_for_function('!audio.paused')
 for i in [39,5,27,18,55,3,20,7,40,11]:
  page.evaluate('''i=>{cellNodes[i].click()}''',i)
 page.wait_for_function('!audio.seeking');page.wait_for_timeout(80)
 assert page.evaluate('active')==11,page.evaluate('({active,clock:audio.currentTime})')
 page.evaluate('''()=>{let input=$('seek');for(const v of [800,55,640,330,930,125,510]){input.value=String(v);input.dispatchEvent(new Event('input',{bubbles:true}))}}''');page.wait_for_function('!audio.seeking');page.wait_for_timeout(80)
 assert page.evaluate('Math.abs(audio.currentTime-data.duration*.51)<.25')
 assert page.evaluate('active===findCell(scoreTime())&&$("grid").querySelectorAll(".cell.active").length===1&&$("currentChord").textContent===label(active)')
 page.evaluate('()=>pause()');assert page.evaluate('()=>cellNodes.map(n=>n.textContent)')==printed
 print('PASS rapid alternating cell clicks, slider input, one cursor, unchanged chord labels',flush=True)
 # Explicitly seeking outside an enabled A/B loop must not bounce to A.
 page.evaluate("()=>{A=1;B=2;loop=true;press('loop',true);seek(1.2);play(false);cellNodes[20].click()}");page.wait_for_function('!audio.seeking');page.wait_for_timeout(80)
 assert page.evaluate('!loop&&active===20&&audio.currentTime>8')
 page.evaluate('()=>pause()')
 # A seek requested before metadata is available should survive decoder startup.
 page.evaluate("""u=>{audio.src=u;audio.load();seekCell(30)}""",uri)
 page.wait_for_function('audio.readyState>=2&&!audio.seeking');assert page.evaluate('active===30&&pendingSeek===null')
 print('PASS A/B manual seek and pre-metadata seek',flush=True)
 # User moves the actual range thumb while audio continues playing.
 page.evaluate('()=>{seek(2);play(false)}');page.wait_for_function('!audio.paused');slider=page.locator('#seek');rect=slider.bounding_box()
 page.mouse.move(rect['x']+rect['width']*.10,rect['y']+rect['height']/2);page.mouse.down();page.mouse.move(rect['x']+rect['width']*.82,rect['y']+rect['height']/2,steps=7);page.wait_for_timeout(80);page.mouse.move(rect['x']+rect['width']*.35,rect['y']+rect['height']/2,steps=4);page.mouse.up();page.wait_for_function('!audio.seeking')
 assert page.evaluate('!sliderDragging&&Math.abs(audio.currentTime-data.duration*.35)<.8&&active===findCell(scoreTime())')
 page.evaluate('()=>pause()')
 # Switch to a shorter video with independent metadata and a new seek target.
 video=Path(__file__).resolve().parent/'fixtures'/'player_test.webm';video_uri='data:video/webm;base64,'+base64.b64encode(video.read_bytes()).decode()
 page.evaluate("""()=>{let f=structuredClone(fixtures['song/test']);f.meta.id='video';f.meta.video=true;f.analysis.cells=f.analysis.cells.slice(0,16);f.analysis.duration=f.analysis.cells.at(-1).end;fixtures['song/video']=f;seekCell(51)}""")
 page.evaluate('()=>loadSong("video")');page.evaluate('u=>{audio.src=u;audio.load();seekCell(8)}',video_uri);page.wait_for_function('audio.readyState>=2&&!audio.seeking')
 assert page.evaluate('song.id==="video"&&active===8&&pendingSeek===null&&cellNodes.length===16')
 page.evaluate('()=>play(false)');page.wait_for_function('!audio.paused');page.evaluate('()=>{cellNodes[12].click();cellNodes[2].click();cellNodes[10].click()}');page.wait_for_function('!audio.seeking');page.wait_for_timeout(90)
 assert page.evaluate('active===10&&$("grid").querySelectorAll(".cell.active").length===1')
 page.evaluate('()=>pause()')
 print('PASS real slider drag, new song metadata, and video seek',flush=True)
 assert not errs,errs
 b.close()
