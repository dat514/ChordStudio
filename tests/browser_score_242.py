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
 browser=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:errors.append(str(e)))
 def mock(r):
  path=r.request.url.split('/api/',1)[-1]
  v={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.4.3','channel':'test','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.4.3','latest':'2.4.0','channel':'test','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}.get(path,{})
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
 fake={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.4.3','channel':'test','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.4.3','latest':'2.4.0','channel':'test','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}
 mockjs=html.new_tag('script');mockjs.string='window.fetch=async (u)=>new Response(JSON.stringify(('+json.dumps(fake)+')[String(u).split("/api/").pop()]||{}),{status:200,headers:{"Content-Type":"application/json"}});';html.head.insert(0,mockjs)
 page.set_content(str(html));page.wait_for_timeout(700)

 page.evaluate("""()=>{song={id:'test',filename:'Test.wav',name:'Grid test',ready:true};let sizes=[4,4,4,4,5,4,3,4,4,4,4,4,4,3,4,4,4,4,4,4,4,4,4,4];let cells=[],i=0;for(let [bar,n] of sizes.entries()){for(let j=0;j<n;j++){cells.push({start:i*.5,end:(i+1)*.5,bar:bar+1,beat:i,beatInBar:j+1,subbeat:0,downbeat:j===0,chord:['F#','G#','A#m','C#'][bar%4],confidence:null,alternatives:[]});i++}}data={duration:i*.5,bpm:120,offset:0,meter:4,subdivision:1,downbeat:0,beatConfidence:.9,tempoCandidates:[120],key:{name:'F# major',relative:'Bb minor'},engine:'BTC (CPU)',waveform:Array(1000).fill(.2),sections:[{startCell:0,endCell:17,label:'Intro'},{startCell:17,endCell:24,label:'Verse 1'},{startCell:24,endCell:40,label:'Chorus 1'},{startCell:40,endCell:56,label:'Verse 2'},{startCell:56,endCell:i,label:'Chorus 2'}],detectedDownbeats:cells.filter(c=>c.downbeat).map(c=>c.beat),cells};show('empty',false);show('workspace');setView('grid');renderAll()}""")
 page.wait_for_timeout(400)

 # All real beat cells must have unique explicit row/column coordinates.
 result=page.evaluate("""()=>{let g=$('grid'),cells=[...g.querySelectorAll('.cell')],coords=cells.map(e=>e.style.gridRow+'|'+e.style.gridColumn),rects=cells.map(e=>e.getBoundingClientRect());let overlap=false;for(let i=0;i<rects.length;i++)for(let j=i+1;j<rects.length;j++){let a=rects[i],b=rects[j];if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)overlap=true;}return {count:cells.length,original:data.cells.length,unique:new Set(coords).size,overlap,rows:g.style.gridTemplateRows.split(' '),heads:[...g.querySelectorAll('.section-heading')].map(e=>getComputedStyle(e).writingMode)}}""")
 assert result['count']==result['original']==result['unique'] and not result['overlap'],result
 assert all(x=='vertical-rl' for x in result['heads'])
 assert all(x in ['7px','var(--cell-height)'] for x in result['rows']),result
 print('Irregular 3/4/5-beat measures and section boundaries: no overlapping cells, no phantom beats')
 assert page.locator('#key').inner_text()=='F# maj'
 assert 'A# min' in page.locator('#relative').inner_text()
 assert page.locator('#grid>.cell[data-i="0"]').inner_text()=='F#'
 # Seek repeatedly, forward and backwards, into every type of beat.
 for t in [0,.6,1.49,2,3.99,7.8,9.1,21.2,4.1,0.1,35.25,11.5,2.5]:
  result=page.evaluate("""t=>{audio.currentTime=t;updateActive(true);let cur=[...$('grid').querySelectorAll('.cell.active')];return {count:cur.length,aria:$('grid').querySelectorAll('[aria-current=true]').length,cell:cur[0]?.dataset.i,label:cur[0]?.dataset.chord,readout:$('currentChord').textContent,expect:findCell(t),source:label(findCell(t))}}""",t)
  assert result['count']==result['aria']==1 and int(result['cell'])==result['expect'] and result['label']==result['readout']==result['source'],result
 print('13 seeks: exactly one cursor, active chord equals raw cell display and current readout')
 page.locator('#notation').select_option('flat');assert page.locator('#key').inner_text()=='Gb maj';assert page.locator('#currentChord').inner_text()=='Ab';assert page.locator('#grid>.cell.active').get_attribute('data-chord')=='Ab'
 page.locator('#notation').select_option('sharp');assert page.locator('#currentChord').inner_text()=='G#';assert page.locator('#key').inner_text()=='F# maj'
 page.locator('#transUp').click();assert page.locator('#key').inner_text()=='G maj';assert page.locator('#currentChord').inner_text()=='A';assert page.locator('#grid>.cell.active').get_attribute('data-chord')=='A'
 page.locator('#transDown').click();assert page.locator('#key').inner_text()=='F# maj';assert page.locator('#grid>.cell.active').get_attribute('data-chord')=='G#'
 print('Sharp/flat naming and transposition synchronized across key, cursor and readout')
 page.evaluate("""()=>{data.key={name:'F♯ major',relative:'B♭ minor'};renderAll();} """)
 assert page.locator('#key').inner_text()=='F# maj' and 'A# min' in page.locator('#relative').inner_text()
 page.evaluate("()=>{data.cells[0].chord='N';renderAll();audio.currentTime=.1;updateActive(true)}")
 assert page.locator('#grid>.cell.active').get_attribute('data-chord')=='N' and page.locator('#currentChord').inner_text()=='N.C.'
 page.evaluate("()=>{audio.currentTime=.6;updateActive(true)}")
 assert page.locator('#grid>.cell.active').get_attribute('data-chord')=='F#' and page.locator('.active-rest-label').count()==0
 print('No-chord/rest playback clears previous text and cursor')
 assert not errors,errors
 browser.close()
srv.shutdown()
