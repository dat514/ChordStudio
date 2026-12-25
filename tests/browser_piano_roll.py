from pathlib import Path
import json,base64
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app'/'web'
cap={'btc':True,'chordnet':True,'qm':True,'local':True,'devices':{'btc':['cpu'],'chordnet':['cpu']},'installation':{x:{'state':'ready','files':True,'complete':True} for x in ['btc','chordnet','vamp']}}
usage={'totalBytes':1550000000,'complete':True,'models':{'btc':{'bytes':1200000000,'complete':True},'chordnet':{'bytes':300000000,'complete':True}},'tools':{'vamp':{'bytes':50000000,'complete':True,'parts':{k:{'bytes':n,'complete':True} for k,n in [('qm-vamp',10000000),('sonic-annotator',20000000),('vamp-pack',20000000)]}}},'retiredUltra':{'present':False}}
r={'duration':8,'events':[{'midi':60,'hz':261.6,'cents':0,'start':.5,'end':1.2},{'midi':64,'hz':329.63,'cents':0,'start':2,'end':3.5}], 'waveform':[.2,.5]*100,'kind':'key','root':'C','key':'C major','candidates':[]}
fake={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.4.1','channel':'test','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.4.1','latest':'2.4.0','channel':'test','available':False},'sound/analyze':r,'storage/media':{'total':0}}
html=BeautifulSoup((root/'index.html').read_text(),'html.parser')
for script in html.find_all('script'):
 if script.get('src'):
  f=root/script['src'].split('?')[0];script.string=f.read_text().replace('</script','<\\/script');del script['src']
for link in html.find_all('link',rel='stylesheet'):
 css=html.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
mockjs=html.new_tag('script');mockjs.string='window.fetch=async (u)=>new Response(JSON.stringify(('+json.dumps(fake)+')[String(u).split("/api/").pop()]||{}),{status:200,headers:{"Content-Type":"application/json"}});';html.head.insert(0,mockjs)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(str(html));page.wait_for_timeout(300)
 page.evaluate('()=>{managedCaps='+json.dumps(cap)+';engineButtons(managedCaps);$("manageDialog").showModal();return refreshModelUsage()}');page.wait_for_timeout(100)
 assert page.locator('.modelSize').count()==7
 assert '50 MB' in page.locator('.modelSize').nth(4).inner_text();assert any(x in page.locator('#modelUsage strong').inner_text() for x in ['1.55','1,55']);page.locator('#manageDialog').evaluate('e=>e.close()')
 page.locator('#navSound').click();page.locator('#soundFile').set_input_files(str(root.parent.parent/'tests/fixtures/player_test.wav'));page.wait_for_function('document.querySelector("#soundAudio").readyState>=2 && !document.querySelector("#soundPlay").disabled')
 # Drag on waveform and check the player before releasing the mouse.
 def t():return page.locator('#soundAudio').evaluate('e=>e.currentTime')
 def near(a,b,tol=.18):assert abs(a-b)<tol,(a,b)
 w=page.locator('#soundWave').bounding_box();y=w['y']+w['height']/2
 page.mouse.move(w['x']+w['width']*.2,y);page.mouse.down();near(t(),1.6);page.mouse.move(w['x']+w['width']*.7,y,steps=8);near(t(),5.6);page.mouse.up();near(t(),5.6)
 # Drag the actual playhead on the grid, with the audio paused.
 head=page.locator('#soundPlayhead').bounding_box();plot=page.locator('.soundPlot').bounding_box();y=head['y']+12
 page.mouse.move(head['x']+head['width']/2,y);page.mouse.down();page.mouse.move(plot['x']+plot['width']*.4,y,steps=8);near(t(),3.2);page.mouse.up();near(t(),3.2)
 # A click on a note still seeks to the note start.
 page.locator('.soundNote').first.click();near(t(),.5)
 # Range works while playing and doesn't pause audio.
 page.locator('#soundPlay').click();page.wait_for_function('!document.querySelector("#soundAudio").paused');w=page.locator('#soundWave').bounding_box();y=w['y']+w['height']/2
 page.mouse.move(w['x']+w['width']*.3,y);page.mouse.down();page.mouse.move(w['x']+w['width']*.65,y,steps=5);near(t(),5.2,.35);assert not page.locator('#soundAudio').evaluate('e=>e.paused');page.mouse.up();page.locator('#soundPlay').click();assert page.locator('#soundAudio').evaluate('e=>e.paused')
 # Zoom + horizontal scroll, correct absolute time while scrubbing in viewport.
 page.locator('#soundZoom').evaluate("e=>{e.value=4;e.dispatchEvent(new Event('input'))}");page.locator('#soundRollScroll').evaluate('e=>e.scrollLeft=600');plot=page.locator('.soundPlot').bounding_box();sc=page.locator('#soundRollScroll').bounding_box();x=sc['x']+180;y=sc['y']+12;page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+150,y,steps=6);near(t(),(x+150-plot['x'])/plot['width']*8);page.mouse.up()
 assert not errors,errors
 page.locator('#soundZoom').evaluate("e=>{e.value=1;e.dispatchEvent(new Event('input'))}");page.screenshot(path=str(root.parent.parent/'docs/images/sound-dark.png'))
 print('Browser checks passed: QM usage, drag waveform, actual playhead, note click, live playback, zoom + scroll.')
 b.close()
