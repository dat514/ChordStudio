import functools,threading,http.server,os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app'/'web'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
cap={'btc':True,'chordnet':False,'local':True,'qm':True,'devices':{'btc':['cpu']},'installation':{'chordnet':{'state':'missing','files':False,'complete':False},'btc':{'state':'ready','files':True,'complete':True},'vamp':{'state':'ready','files':True,'complete':True}}}
usage={'totalBytes':1550000000,'tools':{'vamp':{'bytes':50000000,'complete':True,'parts':{}}},'complete':True,'models':{'btc':{'bytes':1200000000,'complete':True},'chordnet':{'bytes':300000000,'complete':True}},'retiredUltra':{'present':True,'bytes':750000000,'complete':True,'path':'D:/Models/ultra','deletionAllowed':True}}
errors=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':900});page.set_default_timeout(7000);page.on('pageerror',lambda e:errors.append(str(e)))
 def mock(r):
  path=r.request.url.split('/api/',1)[-1]
  v={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.6.9','channel':'stable','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.6.9','latest':'2.4.0','channel':'stable','relation':'older','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}.get(path,{})
  r.fulfill(json=v)
 def route(r):
  from urllib.parse import urlparse
  import mimetypes
  path=urlparse(r.request.url).path
  if path.startswith('/api/'):return mock(r)
  f=root/(path.lstrip('/') or 'index.html')
  if f.is_file():r.fulfill(status=200,body=f.read_bytes(),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
  else:r.fulfill(status=404,body='')
 from bs4 import BeautifulSoup
 html=BeautifulSoup((root/'index.html').read_text(),'html.parser')
 import base64
 html.select_one('.logo img')['src']='data:image/png;base64,'+base64.b64encode((root/'favicon.png').read_bytes()).decode()
 for script in html.find_all('script'):
  if script.get('src'):
   f=root/script['src'].split('?')[0];script.string=f.read_text().replace('</script','<\\/script');del script['src']
 for link in html.find_all('link',rel='stylesheet'):
  css=html.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
 fake={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.6.9','channel':'stable','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.6.9','latest':'2.4.0','channel':'stable','relation':'older','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}
 mockjs=html.new_tag('script');mockjs.string='window.fetch=async (u)=>new Response(JSON.stringify(('+json.dumps(fake)+')[String(u).split("/api/").pop()]||{}),{status:200,headers:{"Content-Type":"application/json"}});';html.head.insert(0,mockjs)
 page.set_content(str(html));page.wait_for_timeout(700)
 page.evaluate('''()=>{song={id:'test',filename:'Test.wav',name:'Grid test',ready:true};data={duration:64,bpm:120,offset:0,meter:4,subdivision:1,downbeat:0,beatConfidence:0.9,tempoCandidates:[120],key:{name:'C major',relative:'A minor'},engine:'BTC (CPU)',waveform:Array(1000).fill(.2),sections:[{startCell:0,endCell:32,label:'Intro'},{startCell:32,endCell:64,label:'Verse 1'},{startCell:64,endCell:96,label:'Chorus 1'},{startCell:96,endCell:128,label:'Verse 2'}],cells:Array.from({length:128},(_,i)=>({start:i/2,end:(i+1)/2,bar:Math.floor(i/4)+1,beat:i,subbeat:0,downbeat:i%4===0,chord:['C','Am','F','G'][Math.floor(i/4)%4],confidence:null,alternatives:[]}))};data.cells[2].chord='G';show('empty',false);show('workspace');setView('grid');renderAll();}''')
 assert page.locator('#grid>.cell').count()==128
 assert page.locator('#grid>.section-heading').count()==4
 assert page.locator('#grid>.section-heading').first.evaluate('(e)=>e.style.gridColumn')=='1'
 assert page.locator('#grid>.section-heading').first.evaluate('(e)=>e.style.gridRowStart')==page.locator('#grid>.cell[data-i="0"]').evaluate('(e)=>e.style.gridRowStart')
 assert page.locator('#grid>.section-heading').first.bounding_box()['x']+page.locator('#grid>.section-heading').first.bounding_box()['width']<=page.locator('#grid>.cell[data-i="0"]').bounding_box()['x']
 assert page.locator('html').get_attribute('data-theme')=='dark'
 assert page.locator('#grid>.downbeat').count()==32
 assert page.locator('#grid>.cell[data-i="0"] .chord-name').inner_text()=='C'
 assert page.locator('#grid>.cell[data-i="1"] .held').count()==1
 assert page.locator('#grid>.cell[data-i="2"] .chord-name').inner_text()=='G'
 assert page.locator('#grid>.cell[data-i="32"]').evaluate('(e)=>e.style.gridColumnStart')=='2'
 page.evaluate('()=>{audio.currentTime=1.5;updateActive(true)}');assert page.locator('#grid>.cell.active').get_attribute('data-i')=='3'
 # The cursor layer must be rounded, with no square fill underneath.
 assert page.locator('.cell.active').evaluate('''e=>parseFloat(getComputedStyle(e,'::before').borderRadius)>=8 &&
    getComputedStyle(e).backgroundColor===getComputedStyle(document.querySelector('#grid>.cell:not(.active)')).backgroundColor''')
 page.locator('#grid>.cell').nth(5).hover()
 page.wait_for_timeout(220)
 assert page.locator('#grid>.cell').nth(5).evaluate("e=>parseFloat(getComputedStyle(e,'::before').opacity)>0")
 page.emulate_media(reduced_motion='reduce')
 assert page.locator('.cell.active').evaluate("e=>getComputedStyle(e,'::before').animationName==='none'")
 page.emulate_media(reduced_motion='no-preference')
 # Both directions settle without hiding the top bar.
 page.locator('#libraryToggle').click()
 page.wait_for_selector('.sidebar',state='hidden',timeout=2000)
 assert not page.locator('.sidebar').is_visible()
 page.locator('#libraryToggle').click()
 page.wait_for_selector('.sidebar:not(.railMoving)',timeout=2000)
 assert page.locator('.sidebar').is_visible()
 assert page.locator('.sidebar').bounding_box()['width']>160
 assert page.locator('#grid .cell').first.evaluate("e=>getComputedStyle(e).boxShadow.includes('inset')")
 assert page.evaluate('''()=>{liveKeyboard([0,4,7]);liveKeyboard([2,5,9]);return document.querySelectorAll('#livePiano .pressed').length===3 && getComputedStyle(document.querySelector('#livePiano .pressed')).animationName==='keyStrike'}''')
 page.evaluate('()=>{lastLiveChord=null;updateActive(true)}')
 page.locator('#youtubeOpen').click()
 page.fill('#youtubeQuery','Studio')
 page.evaluate('''()=>{window.savedFetch=window.fetch;window.fetch=async u=>{
   if(String(u).endsWith('/youtube/status'))return new Response('{"ready":true}');
   if(String(u).endsWith('/youtube/search'))return new Promise(resolve=>{
     window.finishSearch=()=>resolve(new Response(JSON.stringify({results:[{
       title:'Studio test',channel:'Demo',duration:1800,id:'demo',url:'https://www.youtube.com/',thumbnail:'data:,'},
       {title:'Long session',channel:'Demo',duration:5400,id:'long',url:'https://www.youtube.com/',thumbnail:'data:,'}]})));
   });
   return savedFetch(u)
 }}''')
 page.click('#youtubeSearch')
 page.wait_for_function('typeof window.finishSearch==="function"')
 assert page.locator('#youtubeStatus').get_attribute('aria-busy')=='true'
 page.evaluate('finishSearch()')
 page.wait_for_selector('.youtubeResult')
 assert page.locator('.ytButtons a').first.get_attribute('target')=='_blank'
 assert not page.locator('#youtubeStatus').get_attribute('aria-busy')
 assert page.locator('.ytButtons button').first.is_enabled()
 assert page.locator('.ytButtons button').last.is_disabled()
 assert '1h30p' in page.locator('.youtubeResult').last.inner_text()
 assert '30 phút' in page.locator('.ytUnavailable').get_attribute('title')
 assert page.locator('.historyQuery').inner_text()=='Studio'
 page.click('.historyRemove')
 assert page.locator('.historyChip').count()==0
 page.fill('#youtubeQuery','Demo')
 page.click('#youtubeSearch')
 assert page.locator('.historyQuery').inner_text()=='Demo'
 page.click('.historyClear')
 assert not page.locator('#ytHistory').is_visible()
 page.evaluate("()=>{window.fetch=savedFetch;$('youtubeDialog').close()}")
 # Real HTML media playback (not stubbed play/pause).
 import base64
 for media,mime,isvideo in [('player_test.wav','audio/wav',False),('player_test.webm','video/webm',True)]:
  uri='data:'+mime+';base64,'+base64.b64encode((root.parent.parent/"tests"/"fixtures"/media).read_bytes()).decode()
  page.evaluate("""([src,video])=>{pause();song.video=video;audio.classList.toggle('hidden',!video);$('countIn').checked=false;audio.src=src;audio.load()}""",[uri,isvideo])
  page.wait_for_function('audio.readyState>=2',timeout=10000)
  control=page.locator('#audio' if isvideo else '#coverTile')
  control.click();page.wait_for_function('!audio.paused&&audio.currentTime>0.1')
  control.click();page.wait_for_function('audio.paused');before=page.evaluate('audio.currentTime')
  page.wait_for_timeout(200);assert abs(page.evaluate('audio.currentTime')-before)<.03
  assert page.locator('#play').inner_text()=='▶' and page.locator('#coverTile').get_attribute('aria-pressed')=='false'
  control.click();page.wait_for_function('!audio.paused');assert page.evaluate('audio.currentTime')>=before-.03
  control.click();page.wait_for_function('audio.paused')
  assert page.locator('#coverPlaybackIcon').inner_text()=='▶'
  control.focus();page.keyboard.press('Space');page.wait_for_function('!audio.paused')
  page.keyboard.press('Space');page.wait_for_function('audio.paused')
  if isvideo:
   assert page.locator('#videoStage').get_attribute('data-playing')=='false'
   frame=page.locator('#videoStage').bounding_box();vid=page.locator('#audio').bounding_box()
   assert abs(frame['width']-vid['width'])<=2.5 and abs(frame['height']-vid['height'])<=2.5,(frame,vid)
   assert page.locator('#videoStage').evaluate("e=>parseFloat(getComputedStyle(e).borderRadius)")>=10
   assert page.locator('.videoPlayIcon').is_visible()
   page.screenshot(path=str(root.parent.parent/'video.png'))
   control.click();page.wait_for_function('!audio.paused')
   # The media play event updates the indicator asynchronously.
   page.wait_for_selector('#videoStage[data-playing="true"]',timeout=1500)
   assert page.locator('#videoStage').get_attribute('data-playing')=='true'
   assert page.locator('.videoPauseIcon').is_visible()
   control.click();page.wait_for_function('audio.paused')
  print('Actual media toggle OK:',media)
 page.evaluate("()=>{pause();audio.classList.add('hidden');audio.removeAttribute('src');audio.load();song.video=false}")
 assert page.locator('#grid>.section-heading').first.evaluate('e=>getComputedStyle(e).writingMode')=='vertical-rl'
 assert page.locator('#grid>.section-heading').first.bounding_box()['width']<=24
 assert page.locator('#grid>.section-heading').first.bounding_box()['height']>page.locator('#grid>.cell').first.bounding_box()['height']
 page.evaluate("""()=>{song={id:'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',name:'Studio demo',key:'F# major',filename:'studio-demo.wav',ready:true,bpm:120,duration:64,analysisEngine:'BTC (CPU) + Beat This! final0',audio:true};data.engine='BTC + Beat This! (demo)';data.key={name:'F# major',relative:'D# minor'};data.cells.forEach((c,i)=>{c.chord=['F#','D#m','B','C#'][Math.floor(i/4)%4]});renderAll();$('songTitle').textContent=song.name;$('songMeta').textContent='studio-demo.wav · 1:04 · 4 phách/ô · 128 ô hợp âm (dữ liệu mẫu)';$('bpm').textContent='120';$('engine').textContent=data.engine;$('usedEngine').textContent=data.engine;$('duration').textContent='1:04 · 128 ô';$('total').textContent='1:04';$('beatQuality').textContent='Phách theo AI';library=[song,{id:'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb',name:'Practice session',key:'A minor',filename:'practice.wav',bpm:96,duration:124,ready:true,analysisEngine:'ChordNet (CPU)',audio:true},{id:'cccccccccccccccccccccccccccccccc',name:'Remix sketch',key:'C# minor',filename:'remix.wav',bpm:140,duration:185,ready:true,analysisEngine:'BTC (CPU)',audio:true}];fillDetail();renderLibrary();data.waveform=Array.from({length:1000},(_,i)=>.08+.86*Math.abs(Math.sin(i*.031)*Math.sin(i*.37)));if(typeof drawWave==='function')drawWave();}""")
 page.wait_for_timeout(200)
 page.locator('.rightRail').evaluate("n=>n.scrollTop=0")
 page.evaluate("()=>applyTheme('light')");page.wait_for_timeout(200);page.screenshot(path=str(root.parent.parent/'docs/images/analysis-light.png'))
 page.evaluate("()=>applyTheme('dark')");page.wait_for_timeout(350);page.screenshot(path=str(root.parent.parent/'docs/images/analysis-dark.png'));page.evaluate("()=>applyTheme('light')");page.wait_for_timeout(350)
 # Capture the exact v2.6.6 regression using a separate synthetic score.
 page.evaluate("""()=>{window.demoBefore={song,data};const counts=[4,5,3,4,2,2,4,5,3,4,4,4,4,3,5,4,4,4,4,4,4,4,4,4];let cells=[],i=0;counts.forEach((n,b)=>{for(let j=0;j<n;j++,i++)cells.push({start:i*.5,end:(i+1)*.5,bar:b+1,beat:i,beatInBar:j+1,subbeat:0,downbeat:j===0,chord:['F#','D#m','B','C#'][b%4],confidence:null,alternatives:[]})});data={...data,duration:i*.5,cells,sections:[{startCell:0,label:'Intro'},{startCell:24,label:'Verse 1'},{startCell:47,label:'Chorus 1'},{startCell:69,label:'Verse 2'}]};song={...song,name:'Irregular beat demo',filename:'irregular-demo.wav',duration:data.duration};$('songTitle').textContent=song.name;$('total').textContent=fmt(data.duration);renderAll();fillDetail();applyTheme('dark');$('grid').scrollTop=0;updateActive(true,0)}""")
 page.wait_for_timeout(350)
 page.screenshot(path=str(root.parent.parent/'docs/images/grid-irregular-dark.png'))
 page.locator('#settingsBtn').click();page.wait_for_timeout(350)
 page.screenshot(path=str(root.parent.parent/'docs/images/calibration-dark.png'))
 page.evaluate("()=>{$('settings').close();song=demoBefore.song;data=demoBefore.data;$('songTitle').textContent=song.name;$('total').textContent=fmt(data.duration);renderAll();fillDetail();applyTheme('light');delete window.demoBefore}")
 page.evaluate('()=>{engineButtons('+json.dumps(cap)+')}');page.locator('#manageDialog').evaluate('(e)=>e.showModal()')
 assert page.locator('[data-maint="install:btc"]').count()==0
 assert page.locator('[data-maint="fix:btc"]').count()==1
 assert page.locator('[data-maint="install:chordnet"]').count()==1
 assert page.locator('[data-maint="delete:chordnet"]').count()==0
 assert page.locator('[data-maint="fix:ultra"]').count()==0
 assert page.locator('[data-maint="delete:ultra"]').count()==0
 page.evaluate('()=>refreshModelUsage()');page.wait_for_timeout(200)
 assert '1.5' in page.locator('#modelUsage strong').inner_text()
 assert page.locator('.modelSize').count()==7
 assert page.locator('[data-maint="delete:retired-ultra"]').count()==1
 assert page.locator('#retiredModel').is_visible()
 page.evaluate("()=>applyTheme('dark')");page.screenshot(path=str(root.parent.parent/'docs/images/settings-dark.png')); assert page.locator('.enginesBlock').is_visible() and not page.locator('#storageBlock').is_visible(); page.evaluate('''()=>{window.preStorage=fetch;window.fetch=async(u,o)=>{
  if(String(u).endsWith('/storage-overview'))return new Promise(resolve=>{window.finishStorage=()=>resolve(new Response(JSON.stringify({
   totalBytes:1024,groups:{models:1024},models:[],checkedAt:1700000000,complete:true})))});
  return preStorage(u,o)
 }}''')
 page.locator('[data-settings-tab=storage]').click()
 page.wait_for_function('typeof window.finishStorage==="function"')
 assert page.locator('#csStorageOverview').get_attribute('aria-busy')=='true'
 assert page.locator('#csRefreshStorage').is_disabled()
 page.evaluate('finishStorage()')
 page.wait_for_selector('#csRefreshStorage:enabled')
 assert page.locator('.csStorageSegment').count()==1
 page.evaluate('()=>{window.fetch=preStorage}')
 assert page.locator('#storageBlock').is_visible() and not page.locator('.enginesBlock').is_visible(); page.locator('[data-settings-tab=engine]').click()
 page.evaluate('''()=>applyTask({id:'x',state:'running',action:'install',progress:{phase:'download',file:'model.whl',done:25,total:100}})''')
 assert page.locator('#taskProgressPct').inner_text()=='25%'
 page.evaluate('''()=>applyTask({id:'x',state:'running',action:'fix',progress:{phase:'verify',file:'LV-Chordia',done:0,total:0,elapsed:8}})''')
 assert page.locator('#taskProgressPct').inner_text()=='' and page.locator('#taskProgressMeter').evaluate('(e)=>e.hidden')
 assert page.locator('.readyState').count()>=1
 assert page.locator('.readyState').first.evaluate(r"e=>{const rgb=getComputedStyle(e,'::before').backgroundColor.match(/\d+/g).map(Number);return rgb[1]>rgb[0]&&rgb[1]>rgb[2]&&parseFloat(getComputedStyle(e,'::before').width)>0}")
 page.evaluate('()=>checkRelease(false)');page.wait_for_timeout(100);assert 'v2.4.0' in page.locator('#updateInfo').inner_text() and 'v2.6.9' in page.locator('#updateInfo').inner_text() and 'TEST' not in page.locator('#updateInfo').inner_text()
 assert page.locator('#quickChord option').count()==3
 assert page.locator('#engineSelect option').count()==3
 assert page.locator('#importChord option').count()==3
 assert page.locator('#quickChord').input_value()=='btc'
 page.locator('#manageDialog').evaluate('(e)=>e.close()')
 page.locator('#youtubeOpen').click()
 page.locator('#youtubeQuery').fill('https://www.youtube.com/playlist?list=PL123456')
 assert page.locator('#playlistWarning').is_visible()
 assert page.locator('#youtubeSearch').is_disabled()
 assert not page.locator('#playlistSingle').is_visible()
 page.locator('#youtubeQuery').fill('https://www.youtube.com/watch?v=kFY5OoONioI&list=PL123456')
 assert page.locator('#playlistWarning').is_visible() and page.locator('#playlistSingle').is_visible()
 page.locator('#playlistSingle').click()
 assert page.locator('#youtubeQuery').input_value()=='https://www.youtube.com/watch?v=kFY5OoONioI'
 assert not page.locator('#playlistWarning').is_visible()
 page.locator('#youtubeQuery').fill('https://youtu.be/kFY5OoONioI?list=PLabc')
 assert page.locator('#playlistWarning').is_visible()
 page.locator('#youtubeQuery').fill('a song name')
 assert not page.locator('#playlistWarning').is_visible() and page.locator('#youtubeSearch').is_enabled()
 assert not errors,errors
 page.locator('#closeYouTube').click()
 page.evaluate("""()=>{window.calls=[];window.fetch=async(u,o)=>{const path=String(u).split('/api/').pop();const b=o?.body?JSON.parse(o.body):{};calls.push({path,b});let v={};if(path==='library')v=library;if(path==='storage/export-mp3')v={path:'D:/Music/Song B.mp3',folder:'D:/Music',filename:'Song B.mp3',bytes:500000,format:'MP3',verified:true,openAvailable:true};if(path==='storage/cleanup'){library=library.filter(m=>!b.ids.includes(m.id));v={ok:true}};return new Response(JSON.stringify(v),{status:200,headers:{'Content-Type':'application/json'}})};library=[{id:'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',name:'Song A',key:'C major',filename:'a.wav',bpm:128,duration:180,ready:true,analysisEngine:'BTC (CPU) + QM Vamp tracked beats',audio:true},{id:'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb',name:'Song B',key:'Gb minor',filename:'b.wav',bpm:98,duration:140,ready:true,analysisEngine:'ChordFormer (CUDA) + local beat grid',audio:true,video:true},{id:'cccccccccccccccccccccccccccccccc',name:'Old song',bpm:100,duration:145,ready:true,audio:false}];song=library[0];renderLibrary()}""")
 assert page.locator('#library .libraryKey').all_inner_texts()==['C','F#m','—']
 assert page.evaluate("()=>{const old=transpose;transpose=5;const key=libraryKey(library[1]);transpose=old;return key}")=='F#m'
 page.locator('#filter').fill('F#m')
 assert page.locator('#library .librarySongTitle').all_inner_texts()==['Song B']
 page.locator('#filter').fill('')
 assert page.locator('.libraryModel').all_inner_texts()==['BTC','ChordFormer','Model không rõ']
 page.locator('#filter').fill('ChordFormer');assert page.locator('.librarySongRow').count()==1
 page.locator('#filter').fill('');assert page.locator('.librarySongRow').count()==3
 page.locator('.libraryMore').nth(1).click();assert page.locator('.libraryActions').is_visible()
 page.screenshot(path=str(root.parent.parent/'docs/images/library-dark.png'))
 page.locator('.libraryAction').filter(has_text='Lưu MP3').click();assert page.locator('#exportAudioSong').inner_text()=='Song B'
 page.locator('#audioExportPath').fill('D:/Music');page.locator('#confirmAudioExport').click();page.wait_for_timeout(100)
 assert page.evaluate("calls.find(c=>c.path==='storage/export-mp3').b.songId")=='bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb'
 assert page.evaluate('song.id')=='aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'
 page.locator('#cancelAudioExport').click();page.locator('.libraryMore').nth(1).click();page.locator('.libraryAction').filter(has_text='Xóa bài hát').click();assert 'Song B' in page.locator('#confirmBody').inner_text();page.locator('#confirmCancel').click();assert not page.evaluate("calls.some(c=>c.path==='storage/cleanup')")
 page.locator('.libraryMore').nth(1).click();page.locator('.libraryAction').filter(has_text='Xóa bài hát').click();page.locator('#confirmAccept').click();page.wait_for_timeout(150);assert page.evaluate("calls.find(c=>c.path==='storage/cleanup').b.ids") == ['bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb'];assert page.locator('.librarySongRow').count()==2;assert page.evaluate('song.id')=='aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'
 page.locator('.libraryMore').nth(1).click();assert page.locator('.libraryAction').filter(has_text='Lưu MP3').is_disabled();page.keyboard.press('Escape');page.wait_for_selector('.libraryActions',state='detached',timeout=1500);assert page.locator('.libraryActions').count()==0
 # Re-open demo, then check the working layouts and all dialog shells at real viewport sizes.
 page.evaluate("()=>{song=library[0];show('workspace');show('empty',false);renderAll();fillDetail();applyTheme('dark')}")
 for width,height in [(1920,1080),(1440,900),(1280,720),(1024,768),(768,1024),(390,844)]:
  page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(200)
  assert page.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+2"),(width,page.evaluate('document.documentElement.scrollWidth'))
  assert page.locator('#grid').is_visible() and page.locator('#rightPlayer').is_visible() and page.locator('#miniDiagrams').is_visible(),width
  result=page.evaluate("()=>{let a=[...$('grid').querySelectorAll('.cell')];return {n:a.length,unique:new Set(a.map(e=>e.style.gridRow+'|'+e.style.gridColumn)).size,visible:!!a[0]?.offsetWidth}}");assert result['n']==result['unique'] and result['visible'],(width,result)
  if width==390:page.screenshot(path=str(root.parent.parent/'docs/images/mobile.png'),full_page=True)
  if width==1920:page.screenshot(path=str(root.parent.parent/'docs/images/desktop-1920.png'))
 page.set_viewport_size({'width':1440,'height':900});page.wait_for_timeout(250)
 page.wait_for_selector('#toast',state='hidden',timeout=8000)
 # Use actual nav handlers to test other functional pages.
 page.locator('#navChords').click();assert page.locator('#chordCatalog').is_visible();page.locator('#catalogSearch').fill('F#');page.wait_for_timeout(150);assert page.locator('#catalogGrid button').count()>0;page.screenshot(path=str(root.parent.parent/'docs/images/catalog-dark.png'))
 page.locator('#navTools').click();assert page.locator('#producerTools').is_visible();page.wait_for_timeout(480);page.screenshot(path=str(root.parent.parent/'docs/images/tools-dark.png'))
 page.locator('#navSound').click();assert page.locator('#soundPage').is_visible();page.locator('#navAnalysis').click();assert page.locator('#grid').is_visible()
 page.locator('#navPractice').click();assert page.locator('#mixPanel').is_visible();page.locator('#mixToggle').click()
 for dialog in ['settings','engineHelp','editDialog','manageDialog','releaseDialog','taskPrompt','importDialog','youtubeDialog','exportAudioDialog','storageDialog','appConfirm']:
  page.evaluate("id=>$(id).showModal()",dialog);page.wait_for_timeout(30)
  box=page.locator('#'+dialog).bounding_box();assert box and box['width']<=1440 and box['height']<=900,(dialog,box)
  page.evaluate("id=>$(id).close()",dialog)
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200)
 for dialog in ['settings','engineHelp','editDialog','manageDialog','releaseDialog','taskPrompt','importDialog','youtubeDialog','exportAudioDialog','storageDialog','appConfirm']:
  page.evaluate("id=>$(id).showModal()",dialog);page.wait_for_timeout(30)
  box=page.locator('#'+dialog).bounding_box();assert box and box['width']<=390 and box['height']<=844,(dialog,box)
  page.evaluate("id=>$(id).close()",dialog)
 print('All navigation views, 11 modal shells at desktop and mobile, 6 viewport sizes verified (fixture data).')
 assert not errors,errors
 print('Browser checks passed: beat grid, engine state, actual download progress, playlist warning, library metadata, target-specific MP3 export/delete and confirmation.')
 browser.close()
srv.shutdown()
