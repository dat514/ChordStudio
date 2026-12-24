from pathlib import Path
import json,math,random,re,os,shutil,io,wave,struct
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]; web=ROOT/'web';out=Path(os.environ.get('CHORDSTUDIO_TEST_OUTPUT',str(ROOT/'test-output')));out.mkdir(parents=True,exist_ok=True);rng=random.Random(31);beat=60/183.99;labels=['C#','F#','G#','A#m','Fm','F#','G#','A#m','C#m','D#m','F'];cells=[]
for i in range(761):
 chord='N' if i<4 else labels[(i-4)//4%len(labels)]
 if i>10 and i%17==0:chord='Fm'
 if i in (24,25,76,130,760):chord='N'
 cells.append(dict(chord=chord,start=i*beat,end=(i+1)*beat,bar=(i-4)//4+1,beat=i-4,downbeat=i>=4 and (i-4)%4==0,confidence=.4 if i%13==0 else .9,alternatives=['C#','F#']))
r=dict(cells=cells,duration=761*beat,bpm=183.99,meter=4,subdivision=1,offset=.073,downbeat=0,key={'name':'C# major','relative':'Bb minor'},waveform=[min(1,.2+abs(math.sin(i*.08))*.35+rng.random()*.42) for i in range(1200)],options={'detail':'extended'},tempoCandidates=[92,184],engine='Chordino · QM Vamp')
m={'id':'a'*32,'name':'ChordStudio Demo','filename':'ChordStudio Demo.wav','bpm':183.99,'duration':r['duration'],'ready':True,'cover':False};fixture={'meta':m,'analysis':r,'edits':{}}
mock='const fixture='+json.dumps(fixture)+''';let storage={home:'D:/Music/ChordStudio',nextHome:'D:/Music/ChordStudio',openAvailable:true,changeAvailable:true,restartRequired:false};let engineStorage={path:'D:/Music/ChordStudio/engines',defaultPath:'D:/Music/ChordStudio/engines',configured:false,deletionAllowed:true};let currentMockTask={state:'idle',id:'',log:''};window.fetch=async(path,init)=>{let res=path==='/api/sound/analyze'?{mode:'mono',duration:4,events:[{start:0,end:.9,midi:60,hz:261.63,cents:0.2,contour:[[0,0],[.4,5],[.9,-2]]},{start:1,end:1.85,midi:64,hz:329.63,cents:0,contour:[]},{start:2,end:2.9,midi:67,hz:392,cents:0,contour:[]},{start:3,end:4,midi:72,hz:523.25,cents:0,contour:[]}],kind:'ambiguous',root:'C',key:null,candidates:[{name:'C major',score:.87}],waveform:Array.from({length:300},(_,i)=>.22+Math.abs(Math.sin(i*.29))*.52)}:path==='/api/library'?[fixture.meta]:path.startsWith('/api/song/')?fixture:path==='/api/capabilities'?{local:true,low:true,chordino:true,qm:true,mid:false,ultra:false,devices:{mid:[],ultra:[]}}:path==='/api/desktop/status'?{version:'2.3.5',prefs:{onlineArtwork:true},storage,engineStorage}:path==='/api/desktop/release'?{state:'ok',current:'2.3.5',latest:'2.3.6',available:true,url:'https://github.com/dat514/ChordStudio/releases/tag/v2.3.6',notes:'Sample update'}:path==='/api/desktop/storage'?(JSON.parse(init.body).action==='choose'?(storage={...storage,nextHome:'E:/Audio/ChordStudio',restartRequired:true}):storage):path==='/api/desktop/engine-location'?(()=>{let q=JSON.parse(init.body);if(q.action==='scan')return {matches:[{path:'E:/Old/ChordStudio/engines',components:[{engine:'btc',files:['source','weights']},{engine:'sonic-annotator',files:['host']}]}]};if(q.action==='browse')return {path:'E:/Old/ChordStudio'};if(q.action==='new'||q.action==='reuse'){engineStorage={...engineStorage,path:q.path,configured:true,deletionAllowed:q.action==='new'};return {storage:engineStorage,capabilities:{local:true,low:true,chordino:true,qm:true,mid:false,ultra:false,devices:{mid:[],ultra:[]}}}}return {ok:true}})():path==='/api/desktop/task'?currentMockTask:path==='/api/cover/find'?{state:'done',cover:false}:path==='/api/desktop/action'?(currentMockTask={id:'test'+Date.now(),state:'done',action:JSON.parse(init.body).action,log:'Checked remote repository',result:{current:'2.3.5',latest:'2.3.6',available:true,notes:'Sample update'}}):{ok:true};return new Response(JSON.stringify(res),{headers:{'Content-Type':'application/json'}})};'''
shim="<script>const backing={'cs.cursorMode':'chord'};Object.defineProperty(window,'localStorage',{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>{backing[k]=String(v)}}});</script>"
h=(web/'index.html').read_text().replace('<head>','<head>'+shim)
h=re.sub(r'<link[^>]+href="([\w-]+)\.css\?v=\d+"[^>]*>',lambda m:'<style>'+ (web/(m[1]+'.css')).read_text()+'</style>',h)
h=re.sub(r'<script src="([\w-]+)\.js\?v=\d+"></script>',lambda m:'<script>'+ (mock+'\n' if m[1]=='app' else '')+(web/(m[1]+'.js')).read_text()+'</script>',h)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium'),headless=True,args=['--no-sandbox']);pg=b.new_page(viewport={'width':1646,'height':886});errors=[];pg.on('pageerror',lambda e:errors.append(e.stack))
 pg.set_content(h)
 pg.wait_for_timeout(800)
 assert not errors,errors
 pg.wait_for_selector('.songItem',timeout=5000)
 if pg.locator('#releaseDialog').is_visible():pg.locator('#releaseLater').click()
 pg.locator('.songItem').first.click();pg.wait_for_selector('.cell',timeout=5000)
 pg.locator('#displayMode').select_option('beat');assert pg.locator('.cell').count()==761
 pg.locator('#displayMode').select_option('natural');assert pg.locator('.cell').count()==761
 def check_grid():
  geom=pg.evaluate('''()=>{const g=$('grid'),c=[...g.children],r=c.map(x=>x.getBoundingClientRect()),cols=Number(g.style.getPropertyValue('--cols')),down=c.filter(x=>x.classList.contains('downbeat'));return {cols,perBar:data.meter*data.subdivision,widthDelta:Math.max(...r.map(x=>x.width))-Math.min(...r.map(x=>x.width)),heightDelta:Math.max(...r.map(x=>x.height))-Math.min(...r.map(x=>x.height)),spans:c.some(x=>x.style.gridColumnEnd),barX:down.map(x=>Math.round(x.getBoundingClientRect().left*10)/10),count:c.length}}''')
  assert geom['widthDelta']<.1 and geom['heightDelta']<.1 and not geom['spans'],geom
  assert len(set(geom['barX']))==geom['cols']//geom['perBar'],geom
  assert geom['count']==761
  return geom
 check_grid()
 # Rest notation is a visual-only layer. Never add a beat or mark a chord as a rest.
 before=pg.evaluate('JSON.stringify(exportRows())');groups_before=pg.evaluate('JSON.stringify(displayMap)')
 assert pg.evaluate('''()=>[...$('grid').children].every((cell,i)=>Boolean(cell.querySelector('.rest-symbol'))===(raw(i)==='N'))''')
 assert pg.locator('#grid .end-bar').count()==1 and pg.locator('#grid .cell').last.evaluate("el=>el.classList.contains('end-bar')")
 assert pg.locator('#grid .cell[data-rest=quarter]').count()==9
 assert pg.locator('#grid .cell').nth(5).inner_text()==''
 pg.locator('#rhythmMarks').click();assert pg.locator('#grid .rest-symbol').count()==0;assert pg.locator('#grid .rest-label').count()==9;assert pg.locator('#grid .end-bar').count()==0;check_grid()
 assert pg.evaluate('JSON.stringify(exportRows())')==before and pg.evaluate('JSON.stringify(displayMap)')==groups_before
 pg.locator('#rhythmMarks').click();assert pg.evaluate("pref('rhythmMarks','0')")=='1'
 # Full eighth cells and short pickup/rest cells use the correct symbols.
 pg.evaluate('data.subdivision=2;data.bpm/=2;renderAll()');assert pg.locator('#grid .cell[data-rest=eighth]').count()==9
 pg.evaluate('data.subdivision=1;data.bpm*=2;data.cells[0].end/=2;renderAll()');assert pg.locator('#grid .cell').first.inner_text()=='N.C.'
 pg.evaluate('data.cells[0].end*=2;renderAll()');check_grid();assert pg.evaluate('JSON.stringify(exportRows())')==before
 pg.evaluate("""()=>{const a=document.getElementById('audio');let t=0,paused=false;Object.defineProperty(a,'currentTime',{get:()=>t,set:v=>{t=v},configurable:true});Object.defineProperty(a,'paused',{get:()=>paused,configurable:true});a.pause=()=>{paused=true};a.play=async()=>{paused=false};}""")
 for i in range(70):
  state=pg.evaluate('i=>{audio.currentTime=data.cells[i].start+.002;updateActive();return {visual:highlighted,beat:active,expected:displayMap[i],count:$("grid").querySelectorAll(".active").length}}',i)
  assert state['beat']==i and state['visual']==state['expected'] and state['count']==1,state
  assert pg.evaluate('i=>raw(i)===raw(highlighted)',i)
  if i and pg.evaluate('i=>raw(i)!==raw(i-1) || data.cells[i].downbeat',i):assert state['visual']==i,state
 assert pg.evaluate('displayGroups.some(g=>g.length===2)')
 original=pg.evaluate('JSON.stringify(exportRows())');pg.locator('#displayMode').select_option('beat');check_grid();assert pg.evaluate('displayMap.every((v,i)=>v===i)');pg.locator('#displayMode').select_option('natural');assert pg.evaluate('JSON.stringify(exportRows())')==original
 # Test an incomplete opening bar and different row densities, with no stretching.
 pg.evaluate('data.cells.forEach((c,i)=>c.downbeat=i>=3 && (i-3)%4===0);renderAll()');check_grid()
 # Restore original fixture before screenshots.
 pg.evaluate('data.cells.forEach((c,i)=>c.downbeat=i>=4 && (i-4)%4===0);renderAll()');check_grid()
 for density in ['2','6','4']:
  pg.locator('#barsPerRow').select_option(density);check_grid()
 pg.locator('#languageTop').select_option('en');assert pg.locator('#quickAnalyze').inner_text()=='Reanalyze';pg.locator('#quickChord').select_option('low');pg.locator('#quickRhythm').select_option('qm');assert pg.evaluate('nextSettings.engine')=='low';assert pg.evaluate('data.engine')=='Chordino · QM Vamp'
 pg.locator('#quickGuide').click();assert pg.locator('#engineHelp').is_visible();pg.locator('#closeEngineHelp').click()
 pg.evaluate('audio.currentTime=18;tick(true);$("grid").scrollTop=0;show("toast",false)');pg.wait_for_timeout(250);pg.screenshot(path=str(out/'analysis-dark.png'));pg.locator('#grid').screenshot(path=str(out/'grid-dark.png'));pg.locator('#languageTop').select_option('vi');pg.screenshot(path=str(out/'analysis-vietnamese.png'));pg.locator('#themeToggle').click();pg.wait_for_timeout(300);pg.screenshot(path=str(out/'analysis-light.png'));pg.locator('#grid').screenshot(path=str(out/'grid-light.png'))
 pg.locator('#navTools').click();pg.wait_for_selector('#producerTools:visible');assert pg.locator('#pitchSem').inner_text()=='+10';pg.locator('#pitchSwap').click();assert pg.locator('#pitchSem').inner_text()=='-10';pg.locator('[data-pitch-preset="C,4,C,5"]').click();assert pg.locator('#pitchSem').inner_text()=='+12';assert pg.locator('#circle-chart [role=button]').count()==24;pg.screenshot(path=str(out/'tools-light.png'));pg.locator('#themeToggle').click();pg.wait_for_timeout(300);pg.screenshot(path=str(out/'tools-dark.png'))
 
 sample=io.BytesIO()
 with wave.open(sample,'wb') as wav:
  wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(16000);wav.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(2*math.pi*[261.63,329.63,392,523.25][i//16000]*i/16000))) for i in range(64000)))
 pg.locator('#navSound').click();pg.wait_for_selector('#soundPage:visible');pg.locator('#soundFile').set_input_files({'name':'sample.wav','mimeType':'audio/wav','buffer':sample.getvalue()});pg.wait_for_selector('.soundNote');assert pg.locator('.soundNote').count()==4;pg.wait_for_function("document.querySelector('#soundAudio').readyState>=2");pg.locator('#soundPlay').click();pg.wait_for_function("document.querySelector('#soundAudio').currentTime>0.2 && !document.querySelector('#soundAudio').paused");assert pg.locator('.soundNote.is-sounding').count()==1;assert float(pg.locator('#soundPlayhead').evaluate("el=>parseFloat(el.style.left)"))>0;pg.locator('#soundPlay').click();assert pg.evaluate("document.querySelector('#soundAudio').paused");pg.locator('.soundNote').nth(2).click();pg.wait_for_function("Math.abs(document.querySelector('#soundAudio').currentTime-2)<0.05");assert pg.locator('.soundNote.is-sounding').count()==1;wave_before=pg.locator('#soundWave').evaluate('el=>el.toDataURL()');pg.locator('#soundSeek').fill('750');pg.wait_for_function("Math.abs(document.querySelector('#soundAudio').currentTime-3)<0.05");assert pg.locator('#soundWave').evaluate('el=>el.toDataURL()')!=wave_before;assert abs(float(pg.locator('#soundSeek').evaluate("el=>parseFloat(el.style.getPropertyValue('--fill'))"))-75)<1;pg.locator('.soundRuler').click(position={'x':20,'y':10});pg.wait_for_function("document.querySelector('#soundAudio').currentTime<0.5");pg.locator('.soundNote').first.hover();assert 'MIDI 60' in pg.locator('#soundInspect').inner_text();pg.wait_for_selector('.soundHoverTip:visible',timeout=1500);assert '261.63 Hz' in pg.locator('.soundHoverTip').inner_text();assert 'C5' in pg.locator('#soundInspect').inner_text();pg.locator('#soundOctave').select_option('scientific');assert 'C4' in pg.locator('#soundInspect').inner_text();pg.locator('#soundOctave').select_option('fl');pg.locator('#soundZoom').fill('2');pg.locator('#soundZoom').fill('1');pg.evaluate("document.querySelector('#soundPage').scrollTop=0;document.querySelector('#soundRollScroll').scrollTop=0");print('Sound button style',pg.locator('#soundChoose').evaluate("el=>({bg:getComputedStyle(el).backgroundColor,color:getComputedStyle(el).color,opacity:getComputedStyle(el).opacity,disabled:el.disabled,border:getComputedStyle(el).borderColor})"));pg.screenshot(path=str(out/'sound-dark.png'));pg.locator('#themeToggle').click();pg.wait_for_timeout(250);pg.screenshot(path=str(out/'sound-light.png'));pg.locator('#themeToggle').click();pg.locator('#languageTop').select_option('en');assert pg.locator('#soundKey').inner_text()=='Ambiguous key';pg.locator('#languageTop').select_option('vi');
 pg.locator('#navChords').click();pg.wait_for_selector('#chordCatalog:visible');assert pg.locator('#catalogGrid button').count()>200;pg.screenshot(path=str(out/'catalog.png'))
 pg.locator('#navAnalysis').click();pg.locator('#desktopSettings').click();pg.wait_for_selector('.engineBadge');pg.screenshot(path=str(out/'settings.png'));pg.locator('#closeManage').click()
 pg.locator('#youtubeOpen').click();assert pg.locator('#youtubeDialog').is_visible();pg.locator('#closeYouTube').click()
 for w,ht in [(1366,768),(1920,1080),(390,844)]:
  pg.set_viewport_size({'width':w,'height':ht});pg.wait_for_timeout(150)
  print(w,pg.evaluate('document.documentElement.scrollWidth'));
  if pg.evaluate('document.documentElement.scrollWidth')>w+2:print(pg.evaluate('''()=>[...document.querySelectorAll('body *')].filter(el=>el.getBoundingClientRect().right>innerWidth+2 && el.getBoundingClientRect().width>0).slice(0,12).map(el=>[el.tagName,el.id,el.className,el.getBoundingClientRect().right])'''));
  assert pg.evaluate('document.documentElement.scrollWidth')<=w+2;check_grid()
 assert not errors,errors
 print('PASS UI: grouped and original beats, language, engine choices, tools, real WAV playback / seek / pitch cursor, catalog, settings, YouTube dialog, responsive')
 b.close()
