import functools,threading,http.server,os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'web'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
cap={'btc':True,'chordnet':False,'local':True,'qm':True,'devices':{'btc':['cpu']},'installation':{'chordnet':{'state':'missing','files':False,'complete':False},'btc':{'state':'ready','files':True,'complete':True},'vamp':{'state':'ready','files':True,'complete':True}}}
usage={'totalBytes':1550000000,'tools':{'vamp':{'bytes':50000000,'complete':True,'parts':{}}},'complete':True,'models':{'btc':{'bytes':1200000000,'complete':True},'chordnet':{'bytes':300000000,'complete':True}},'retiredUltra':{'present':True,'bytes':750000000,'complete':True,'path':'D:/Models/ultra','deletionAllowed':True}}
errors=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:errors.append(str(e)))
 def mock(r):
  path=r.request.url.split('/api/',1)[-1]
  v={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.4.0','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.4.0','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}.get(path,{})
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
 for script in html.find_all('script'):
  if script.get('src'):
   f=root/script['src'].split('?')[0];script.string=f.read_text().replace('</script','<\\/script');del script['src']
 for link in html.find_all('link',rel='stylesheet'):
  css=html.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
 fake={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.4.0','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.4.0','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}
 mockjs=html.new_tag('script');mockjs.string='window.fetch=async (u)=>new Response(JSON.stringify(('+json.dumps(fake)+')[String(u).split("/api/").pop()]||{}),{status:200,headers:{"Content-Type":"application/json"}});';html.head.insert(0,mockjs)
 page.set_content(str(html));page.wait_for_timeout(700)
 page.evaluate('''()=>{song={id:'test',filename:'Test.wav',name:'Grid test',ready:true};data={duration:64,bpm:120,offset:0,meter:4,subdivision:1,downbeat:0,beatConfidence:0.9,tempoCandidates:[120],key:{name:'C major',relative:'A minor'},engine:'BTC (CPU)',waveform:Array(1000).fill(.2),sections:[{startCell:0,endCell:32,label:'Intro'},{startCell:32,endCell:64,label:'Verse 1'},{startCell:64,endCell:96,label:'Chorus 1'},{startCell:96,endCell:128,label:'Verse 2'}],cells:Array.from({length:128},(_,i)=>({start:i/2,end:(i+1)/2,bar:Math.floor(i/4)+1,beat:i,subbeat:0,downbeat:i%4===0,chord:['C','Am','F','G'][Math.floor(i/4)%4],confidence:null,alternatives:[]}))};data.cells[2].chord='G';show('empty',false);show('workspace');setView('grid');renderAll();}''')
 assert page.locator('#grid>.cell').count()==128
 assert page.locator('#grid>.section-heading').count()==4
 assert page.locator('#grid>.section-heading').first.evaluate('(e)=>e.style.gridColumn')=='1'
 assert page.locator('#grid>.section-heading').first.evaluate('(e)=>e.style.gridRowStart')==page.locator('#grid>.cell[data-i="0"]').evaluate('(e)=>e.style.gridRowStart')
 assert page.locator('#grid>.section-heading').first.bounding_box()['x']+page.locator('#grid>.section-heading').first.bounding_box()['width']<=page.locator('#grid>.cell[data-i="0"]').bounding_box()['x']
 assert page.locator('html').get_attribute('data-theme')=='light'
 assert page.locator('#grid>.downbeat').count()==32
 assert page.locator('#grid>.cell[data-i="0"] .chord-name').inner_text()=='C'
 assert page.locator('#grid>.cell[data-i="1"] .held').count()==1
 assert page.locator('#grid>.cell[data-i="2"] .chord-name').inner_text()=='G'
 assert page.locator('#grid>.cell[data-i="32"]').evaluate('(e)=>e.style.gridColumnStart')=='2'
 page.evaluate('()=>{audio.currentTime=1.5;updateActive(true)}');assert page.locator('#grid>.cell.active').get_attribute('data-i')=='3'
 # Real HTML media playback (not stubbed play/pause).
 import base64
 for media,mime,isvideo in [('player_test.wav','audio/wav',False),('player_test.webm','video/webm',True)]:
  uri='data:'+mime+';base64,'+base64.b64encode((root.parent/"tests"/"fixtures"/media).read_bytes()).decode()
  page.evaluate("""([src,video])=>{pause();song.video=video;audio.classList.toggle('hidden',!video);$('countIn').checked=false;audio.src=src;audio.load()}""",[uri,isvideo])
  page.wait_for_function('audio.readyState>=2',timeout=10000)
  control=page.locator('#audio' if isvideo else '#coverTile')
  control.click();page.wait_for_function('!audio.paused&&audio.currentTime>0.1')
  control.click();page.wait_for_function('audio.paused');before=page.evaluate('audio.currentTime')
  page.wait_for_timeout(200);assert abs(page.evaluate('audio.currentTime')-before)<.03
  assert page.locator('#play').inner_text()=='▶' and page.locator('#coverTile').get_attribute('aria-pressed')=='false'
  control.click();page.wait_for_function('!audio.paused');assert page.evaluate('audio.currentTime')>=before-.03
  page.locator('#coverTile').click();page.wait_for_function('audio.paused')
  assert page.locator('#coverPlaybackIcon').inner_text()=='▶'
  control.focus();page.keyboard.press('Space');page.wait_for_function('!audio.paused')
  page.keyboard.press('Space');page.wait_for_function('audio.paused')
  print('Actual media toggle OK:',media)
 page.evaluate("()=>{pause();audio.classList.add('hidden');audio.removeAttribute('src');audio.load();song.video=false}")
 assert page.locator('#grid>.section-heading').first.evaluate('e=>getComputedStyle(e).writingMode')=='vertical-rl'
 assert page.locator('#grid>.section-heading').first.bounding_box()['width']<=24
 assert page.locator('#grid>.section-heading').first.bounding_box()['height']>page.locator('#grid>.cell').first.bounding_box()['height']
 page.screenshot(path=str(root.parent/'docs/images/analysis-light.png'))
 page.evaluate("()=>applyTheme('dark')");page.screenshot(path=str(root.parent/'docs/images/analysis-dark.png'));page.evaluate("()=>applyTheme('light')")
 page.evaluate('()=>{engineButtons('+json.dumps(cap)+')}');page.locator('#manageDialog').evaluate('(e)=>e.showModal()')
 assert page.locator('[data-maint="install:btc"]').count()==0
 assert page.locator('[data-maint="fix:btc"]').count()==1
 assert page.locator('[data-maint="install:chordnet"]').count()==1
 assert page.locator('[data-maint="delete:chordnet"]').count()==0
 assert page.locator('[data-maint="fix:ultra"]').count()==0
 assert page.locator('[data-maint="delete:ultra"]').count()==0
 page.evaluate('()=>refreshModelUsage()');page.wait_for_timeout(200)
 assert '1.5' in page.locator('#modelUsage strong').inner_text()
 assert page.locator('.modelSize').count()==3
 assert page.locator('[data-maint="delete:retired-ultra"]').count()==1
 assert page.locator('#retiredModel').is_visible()
 page.screenshot(path=str(root.parent/'docs/images/settings-dark.png'))
 page.evaluate('''()=>applyTask({id:'x',state:'running',action:'install',progress:{phase:'download',file:'model.whl',done:25,total:100}})''')
 assert page.locator('#taskProgressPct').inner_text()=='25%'
 page.evaluate('''()=>applyTask({id:'x',state:'running',action:'fix',progress:{phase:'verify',file:'LV-Chordia',done:0,total:0,elapsed:8}})''')
 assert page.locator('#taskProgressPct').inner_text()=='' and page.locator('#taskProgressMeter').evaluate('(e)=>e.hidden')
 assert page.locator('.readyState').count()>=1
 assert page.locator('.readyState').first.evaluate("e=>getComputedStyle(e,'::before').backgroundColor")=='rgb(39, 204, 112)'
 assert page.locator('#quickChord option').count()==2
 assert page.locator('#engineSelect option').count()==2
 assert page.locator('#importChord option').count()==2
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
 page.evaluate("""()=>{window.calls=[];window.fetch=async(u,o)=>{const path=String(u).split('/api/').pop();const b=o?.body?JSON.parse(o.body):{};calls.push({path,b});let v={};if(path==='library')v=library;if(path==='storage/export-mp3')v={path:'D:/Music/Song B.mp3'};if(path==='storage/cleanup'){library=library.filter(m=>!b.ids.includes(m.id));v={ok:true}};return new Response(JSON.stringify(v),{status:200,headers:{'Content-Type':'application/json'}})};library=[{id:'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',name:'Song A',filename:'a.wav',bpm:128,duration:180,ready:true,analysisEngine:'BTC (CPU) + QM Vamp tracked beats',audio:true},{id:'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb',name:'Song B',filename:'b.wav',bpm:98,duration:140,ready:true,analysisEngine:'ChordFormer (CUDA) + local beat grid',audio:true,video:true},{id:'cccccccccccccccccccccccccccccccc',name:'Old song',bpm:100,duration:145,ready:true,audio:false}];song=library[0];renderLibrary()}""")
 assert page.locator('.libraryModel').all_inner_texts()==['BTC','ChordFormer','Model không rõ']
 page.locator('#filter').fill('ChordFormer');assert page.locator('.librarySongRow').count()==1
 page.locator('#filter').fill('');assert page.locator('.librarySongRow').count()==3
 page.locator('.libraryMore').nth(1).click();assert page.locator('.libraryActions').is_visible()
 page.screenshot(path=str(root.parent/'docs/images/library-dark.png'))
 page.locator('.libraryAction').filter(has_text='Lưu MP3').click();assert page.locator('#exportAudioSong').inner_text()=='Song B'
 page.locator('#audioExportPath').fill('D:/Music');page.locator('#confirmAudioExport').click();page.wait_for_timeout(100)
 assert page.evaluate("calls.find(c=>c.path==='storage/export-mp3').b.songId")=='bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb'
 assert page.evaluate('song.id')=='aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'
 page.locator('#cancelAudioExport').click();page.locator('.libraryMore').nth(1).click();page.locator('.libraryAction').filter(has_text='Xóa bài hát').click();assert 'Song B' in page.locator('#confirmBody').inner_text();page.locator('#confirmCancel').click();assert not page.evaluate("calls.some(c=>c.path==='storage/cleanup')")
 page.locator('.libraryMore').nth(1).click();page.locator('.libraryAction').filter(has_text='Xóa bài hát').click();page.locator('#confirmAccept').click();page.wait_for_timeout(150);assert page.evaluate("calls.find(c=>c.path==='storage/cleanup').b.ids") == ['bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb'];assert page.locator('.librarySongRow').count()==2;assert page.evaluate('song.id')=='aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'
 page.locator('.libraryMore').nth(1).click();assert page.locator('.libraryAction').filter(has_text='Lưu MP3').is_disabled();page.keyboard.press('Escape');assert page.locator('.libraryActions').count()==0
 assert not errors,errors
 print('Browser checks passed: beat grid, engine state, actual download progress, playlist warning, library metadata, target-specific MP3 export/delete and confirmation.')
 browser.close()
srv.shutdown()
