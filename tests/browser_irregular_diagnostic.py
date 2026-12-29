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
  v={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.4.1','channel':'test','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.4.1','latest':'2.4.0','channel':'test','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}.get(path,{})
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
 fake={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.4.1','channel':'test','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.4.1','latest':'2.4.0','channel':'test','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}
 mockjs=html.new_tag('script');mockjs.string='window.fetch=async (u)=>new Response(JSON.stringify(('+json.dumps(fake)+')[String(u).split("/api/").pop()]||{}),{status:200,headers:{"Content-Type":"application/json"}});';html.head.insert(0,mockjs)
 page.set_content(str(html));page.wait_for_timeout(700)

 page.evaluate("""()=>{song={id:'test',filename:'Test.wav',name:'Grid test',ready:true};let sizes=[4,4,4,4,5,4,3,4,2,2,2,2,4,3,4,4,4,4,4,4,4,4,4,4,33,1,4];let cells=[],i=0;for(let [bar,n] of sizes.entries()){for(let j=0;j<n;j++){cells.push({start:i*.5,end:(i+1)*.5,bar:bar+1,beat:i,beatInBar:j+1,subbeat:0,downbeat:j===0,chord:['F#','G#','A#m','C#'][bar%4],confidence:null,alternatives:[]});i++}}data={duration:i*.5,bpm:120,offset:0,meter:4,subdivision:1,downbeat:0,beatConfidence:.9,tempoCandidates:[120],key:{name:'F# major',relative:'Bb minor'},engine:'BTC (CPU)',waveform:Array(1000).fill(.2),sections:[{startCell:0,endCell:17,label:'Intro'},{startCell:17,endCell:24,label:'Verse 1'},{startCell:24,endCell:40,label:'Chorus 1'},{startCell:40,endCell:56,label:'Verse 2'},{startCell:56,endCell:i,label:'Chorus 2'}],detectedDownbeats:cells.filter(c=>c.downbeat).map(c=>c.beat),cells};show('empty',false);show('workspace');setView('grid');renderAll()}""")
 page.wait_for_timeout(400)
 result=page.evaluate("""()=>{const g=$('grid'),nodes=[...g.querySelectorAll('.cell')],rows={};const overlaps=[];for(let n of nodes){const r=n.getBoundingClientRect();let k=n.style.gridRow+'|'+n.style.gridColumnStart;rows[k]=(rows[k]||0)+1;}for(let i=0;i<nodes.length;i++){let a=nodes[i].getBoundingClientRect();for(let j=i+1;j<nodes.length;j++){let b=nodes[j].getBoundingClientRect();if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)overlaps.push([i,j]);}}return {cols:getComputedStyle(g).gridTemplateColumns,rows:getComputedStyle(g).gridTemplateRows,overlaps,duplicateCoords:Object.entries(rows).filter(([k,v])=>v>1),key:$('key').textContent,first:nodes[0].textContent,active:nodes.filter(n=>n.classList.contains('active')).map(n=>n.dataset.i),rowData:nodes.map(n=>[n.dataset.i,n.style.gridRow,n.style.gridColumnStart,n.offsetTop,n.offsetHeight]).slice(0,45)}}""")
 assert not result['overlaps'] and not result['duplicateCoords'],result
 assert not errors,errors
 for width in (1440,1024,390):
  page.set_viewport_size({'width':width,'height':900})
  page.wait_for_timeout(300)
  check=page.evaluate('''()=> {
   layoutGrid();
   const cells=Array.from(document.querySelectorAll('#grid>.cell'));
   const holes=[],wrong=[],sizes=[],spans=[],gap=parseFloat(getComputedStyle($('grid')).columnGap)||0;
   cells.forEach((cell,i)=>{
    const prev=cells[i-1],box=cell.getBoundingClientRect();
    sizes.push([box.width,box.height]);spans.push(cell.style.gridColumnEnd);
    if(prev&&prev.style.gridRow===cell.style.gridRow){
     const distance=box.left-prev.getBoundingClientRect().right;
     if(Math.abs(distance-gap)>1)holes.push([i,distance]);
    }
    updateActive(true,data.cells[i].start);
    if(!cell.classList.contains('active')||Number(cell.dataset.i)!==i)wrong.push(i);
   });
   const widths=sizes.map(s=>s[0]),heights=sizes.map(s=>s[1]);
   return {holes,wrong,count:cells.length,expected:data.cells.length,widthSpread:Math.max(...widths)-Math.min(...widths),heightSpread:Math.max(...heights)-Math.min(...heights),badSpans:spans.filter(s=>s!=='span 1')};
  }''')
  assert check['count']==check['expected'] and not check['holes'] and not check['wrong'] and not check['badSpans'] and check['widthSpread']<1 and check['heightSpread']<1,check
  print('Irregular grid passed',width,check)
 browser.close()
srv.shutdown()
