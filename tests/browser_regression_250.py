import json, os, base64
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
root=Path(os.environ.get('CS_TEST_WEB',Path(__file__).resolve().parents[1]/'app'/'web'))
cap={'btc':True,'chordnet':True,'lv-chordia':False,'beat':True,'casm':True,'qm':True,'devices':{'btc':['cpu'],'chordnet':['cpu'],'beat':['cpu']},'installation':{k:{'state':'ready','files':True,'complete':True,'casmReady':k=='beat-this'} for k in ['btc','chordnet','beat-this','vamp']}}
usage={'totalBytes':4400590000,'complete':True,'models':{k:{'bytes':n,'complete':True} for k,n in [('btc',1410000000),('chordnet',1300000000),('beat-this',1670000000)]},'tools':{'vamp':{'bytes':20590000,'complete':True,'parts':{}}}}
fixture={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.5.0','channel':'stable','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.5.0','latest':'2.4.0','channel':'stable','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0,'songs':[]}}
html=BeautifulSoup((root/'index.html').read_text(),'html.parser')
for s in html.find_all('script',src=True):
 s.string=(root/s['src'].split('?')[0]).read_text().replace('</script','<\\/script');del s['src']
for link in html.find_all('link',rel='stylesheet'):
 css=html.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
for img in html.find_all('img',src=True):
 f=root/img['src'].split('?')[0]
 if f.is_file() and f.suffix in ('.svg','.png'):img['src']='data:'+('image/svg+xml' if f.suffix=='.svg' else 'image/png')+';base64,'+base64.b64encode(f.read_bytes()).decode()
s=html.new_tag('script');s.string='window.fixtures='+json.dumps(fixture)+'; window.fetch=async(u)=>new Response(JSON.stringify(fixtures[String(u).split("/api/").pop()]||{}),{headers:{"Content-Type":"application/json"}});';html.head.insert(0,s)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'],headless=True);page=b.new_page(viewport={'width':1440,'height':900});errs=[];page.set_default_timeout(7000);page.on('pageerror',lambda e:errs.append(str(e)));page.set_content(str(html));page.wait_for_timeout(300)
 page.evaluate('''()=>{for (const [id,n] of [['long',96],['short',8],['medium',64]]){const cells=Array.from({length:n},(_,i)=>({start:i*.5,end:(i+1)*.5,bar:1+Math.floor(i/4),beat:i,beatInBar:i%4+1,downbeat:i%4===0,chord:['F#','A#m','B','C#'][Math.floor(i/4)%4],confidence:null}));fixtures['song/'+id]={meta:{id,name:id,filename:id+'.wav',ready:true,video:false,cover:false,bytes:1024},analysis:{cells,duration:n*.5,bpm:120,offset:0,meter:4,subdivision:1,downbeat:0,tempoCandidates:[120],key:{name:'F# major',relative:'D# minor'},engine:'BTC (CPU) + Beat This! final0',options:{engine:'btc',rhythm_engine:'beat'},sections:[{startCell:0,label:'Intro 1'},{startCell:4,label:'Verse 1'}],waveform:Array.from({length:240},(_,i)=>.2+.7*Math.abs(Math.sin(i*.1)))},edits:{}}}}''')
 page.evaluate('()=>loadSong("long")');assert page.locator('#grid>.cell').count()==96
 page.evaluate('()=>loadSong("short")');assert page.locator('#grid>.cell').count()==8
 page.evaluate('()=>loadSong("medium")');assert page.locator('#grid>.cell').count()==64
 print('PASS long -> short -> medium: no stale layout')
 if os.environ.get('CS_BASELINE'):b.close();raise SystemExit
 # A genuine HTML audio clock, decoded from a local fixture, drives all readouts.
 import wave,io,struct,math
 buf=io.BytesIO()
 with wave.open(buf,'wb') as w:
  w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(b''.join(struct.pack('<h',int(6000*math.sin(2*math.pi*220*i/16000)*(.3+.7*(i%8000<1000)))) for i in range(16000*32)))
 uri='data:audio/wav;base64,'+base64.b64encode(buf.getvalue()).decode()
 page.evaluate('u=>{audio.src=u;audio.load();$("countIn").checked=false}',uri);page.wait_for_function('audio.readyState>=2');page.evaluate('()=>play(false)');page.wait_for_function('audio.currentTime>.12');
 # The printed chord score must never change when the playback cursor moves.
 # Capture actual labels, including blank held beats; compare on every seek.
 printed=page.evaluate("""()=>[...$('grid').querySelectorAll('.cell')].map(c=>c.dataset.rest?'REST:'+c.dataset.rest:c.dataset.printed)""")
 assert '' in printed and 'F#' in printed
 for t in [0.02,.49,.52,1.5,2.03,9.25,3.1,15.2,30.7,5.1]:
  page.evaluate('t=>seek(t)',t);page.wait_for_function('active===findCell(scoreTime()) && document.querySelectorAll("#grid>.cell.active").length===1',timeout=1500)
  res=page.evaluate('''()=>({expected:findCell(scoreTime()),actual:active,count:$('grid').querySelectorAll('.cell.active').length,shown:$('currentChord').textContent,cell:$('grid').querySelector('.cell.active')?.dataset.chord,keys:$('livePiano').querySelectorAll('svg').length})''')
  assert abs(res['actual']-res['expected'])<=1 and res['count']==1 and res['shown']==res['cell'] and res['keys']==1,res
  actual_labels=page.evaluate("""()=>[...$('grid').querySelectorAll('.cell')].map(c=>c.dataset.rest?'REST:'+c.dataset.rest:c.textContent)""")
  assert actual_labels==printed,[(i,a,b) for i,(a,b) in enumerate(zip(actual_labels,printed)) if a!=b]
 # Watch normal playback crossing multiple beats, not just forced seek events.
 page.evaluate('''()=>{seek(0.1);window.scoreMutations=[];window.scoreObserver=new MutationObserver(records=>scoreMutations.push(...records.map(r=>r.type)));scoreObserver.observe($('grid'),{subtree:true,childList:true,characterData:true});}''')
 page.wait_for_function('audio.currentTime>1.65',timeout=6000)
 page.evaluate('()=>pause()')
 assert page.evaluate('()=>{scoreObserver.disconnect();return scoreMutations}')==[]
 assert page.evaluate('''()=>[...$('grid').querySelectorAll('.cell')].map(c=>c.textContent)''')==printed
 print('PASS real media clock, seek, continuous playback, single cursor/live chord and immutable printed score')
 page.evaluate('()=>{seek(2.01);setSyncOffset(200)}');assert page.evaluate('active')==3;page.evaluate('()=>setSyncOffset(0)');assert page.evaluate('active')==4;print('PASS visual calibration without changing source cells')
 page.evaluate('''()=>{library=[{...song,name:'Studio session',bpm:120,duration:data.duration,ready:true,analysisEngine:'BTC (CPU)'},{id:'other',name:'Practice session',filename:'practice.wav',bpm:110,duration:175,ready:true,analysisEngine:'ChordNet (CPU)',audio:true}];renderLibrary()}''')
 row=page.locator('.librarySongRow').first;more=row.locator('.libraryMore');assert more.bounding_box()['x']+more.bounding_box()['width']<=row.bounding_box()['x']+row.bounding_box()['width']
 more.click();assert page.locator('.libraryActions').is_visible() and page.evaluate('song.id')=='medium';page.keyboard.press('Escape');assert page.locator('.libraryActions').count()==0
 assert page.evaluate('''()=>cellNodes.filter((n,i)=>isScoreBarStart(data.cells,i)).every(n=>n.classList.contains('downbeat')&&getComputedStyle(n,'::after').width==='3px')''')
 assert page.evaluate('''()=>{let n=$('livePiano').querySelector('svg');return n&&n.querySelectorAll('.live-key.pressed').length===3}''')
 print('PASS integrated library menu, barline rules, persistent live piano')
 page.evaluate('()=>{song.name="Studio session";$("detailTitle").textContent=song.name;$("songTitle").textContent=song.name;seek(2.75);fillDetail();applyTheme("dark")}');page.wait_for_function('$("toast").classList.contains("hidden")',timeout=10000);page.screenshot(path=str(root.parent.parent/'docs/images/analysis-dark.png'))
 page.evaluate('()=>applyTheme("light")');page.wait_for_timeout(150);page.screenshot(path=str(root.parent.parent/'docs/images/analysis-light.png'));page.evaluate('()=>applyTheme("dark")');page.wait_for_timeout(350)
 page.locator('#desktopSettings').click();page.locator('[data-settings-tab=engine]').click();page.wait_for_function('!!document.querySelector("#modelUsage strong")');assert page.locator('.engineRow').count()==7
 assert page.locator('.engineRow .readyState').count()==4;assert page.locator('.engineRow [data-maint^="delete:"]:visible').count()==0
 page.locator('.engineRow .engineMore summary').first.click();page.wait_for_selector('.engineMenu:popover-open');assert page.locator('.engineRow [data-maint="delete:btc"]').is_visible();page.locator('.engineRow .engineMore summary').first.click();page.wait_for_timeout(80)
 page.evaluate("()=>{renderEngineStorage({path:'D:/Music/ChordStudio/engines',configured:true,deletionAllowed:true,folders:{btc:'D:/Music/ChordStudio/engines/chords/btc',chordnet:'D:/Music/ChordStudio/engines/chords/chordnet/very-long-directory-name-with-no-spaces',vamp:'D:/Music/ChordStudio/engines/tools/vamp-pack'}});engineButtons(managedCaps)}")
 page.locator('.engineRow .engineMore summary').last.scroll_into_view_if_needed();page.wait_for_timeout(250);page.locator('.engineRow .engineMore summary').last.click();page.wait_for_selector('.engineMenu:popover-open');box=page.locator('.engineMenu:popover-open').bounding_box();dlg=page.locator('#manageDialog').bounding_box();assert box['y']>=dlg['y'] and box['y']+box['height']<=dlg['y']+dlg['height']+1,(box,dlg);page.keyboard.press('Escape');page.wait_for_timeout(100)
 if not page.locator('#manageDialog').is_visible():page.locator('#desktopSettings').click()
 page.locator('[data-settings-tab=general]').click();page.locator('#languageSetting').focus();page.keyboard.press('Space');page.wait_for_timeout(200);assert page.locator('#languageSetting').evaluate("e=>CSS.supports('appearance:base-select')?getComputedStyle(e).appearance==='base-select':true");page.keyboard.press('Escape');page.locator('#languageSetting').select_option('en');page.wait_for_timeout(100);page.locator('#languageSetting').select_option('vi');page.wait_for_timeout(100)
 page.locator('[data-settings-tab=storage]').click();page.locator('#storageBlock .storageDetails').first.locator('summary').click();assert page.locator('#folderLayout').is_visible();assert page.locator('#folderLayout').evaluate('e=>e.scrollWidth<=e.clientWidth+1');page.locator('[data-settings-tab=engine]').click()
 print('PASS bounded engine popover, native accessible select, wrapped folder details')
 page.evaluate('()=>{document.documentElement.dataset.theme="dark"}');page.wait_for_timeout(350);page.screenshot(path=str(root.parent.parent/'docs/images/settings-dark.png'))
 for tab,selector in [('storage','#storageBlock'),('update','#checkUpdate'),('general','#languageSetting'),('engine','#engineActions')]:
  page.locator('[data-settings-tab='+tab+']').click();assert page.locator(selector).is_visible(),tab
 assert page.locator('#onlineArtwork,#coverRefresh').count()==0
 print('PASS four settings tabs, no auto-artwork controls, engine sizes and protected delete menu')
 page.locator('#closeManage').click();page.locator('#navSound').click();assert not page.locator('#drop').is_visible();assert page.locator('#soundDrop').is_visible();page.locator('#soundBack').click()
 page.evaluate('r=>{fixtures["sound/analyze"]=r}',json.loads((root.parent.parent/'tests/fixtures/pitch_demo.json').read_text()))
 page.locator('#navSound').click();page.locator('#soundFile').set_input_files(str(root.parent.parent/'tests/fixtures/pitch_demo.wav'));page.wait_for_function('$("soundAudio").readyState>=2&&!$("soundPlay").disabled');page.locator('.soundNote').nth(2).click();anchor=page.evaluate('$ ("soundAudio").currentTime');page.locator('#soundTitle').click();page.keyboard.press('Space');page.wait_for_function('!$("soundAudio").paused');assert page.evaluate('audio.paused');page.keyboard.press('Space');page.wait_for_function('$("soundAudio").paused');assert page.evaluate('audio.paused');assert abs(page.evaluate('$("soundAudio").currentTime')-anchor)<.05;assert page.locator('.pitch-envelope').count()>0;assert page.locator('.pitch-contour').count()>0;page.evaluate('()=>{document.documentElement.dataset.theme="dark"}');page.wait_for_timeout(300);page.screenshot(path=str(root.parent.parent/'docs/images/sound-dark.png'));page.locator('#soundBack').click();print('PASS Space controls sample only with a song loaded')
 for width,height in [(1280,720),(1024,768),(390,844)]:
  page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(150);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(width,page.evaluate('document.documentElement.scrollWidth'))
  page.locator('#desktopSettings').click();page.locator('[data-settings-tab=engine]').click();assert page.locator('#engineActions').is_visible();page.locator('#closeManage').click()
 print('PASS responsive settings and single sample drop zone')
 assert not errs,errs
 b.close()
