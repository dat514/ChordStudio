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
  v={'library':[],'capabilities':cap,'desktop/model-usage':usage,'desktop/status':{'version':'2.6.2','channel':'stable','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.6.2','latest':'2.4.0','channel':'stable','relation':'older','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}.get(path,{})
  r.fulfill(json=v)
 def route(r):
  from urllib.parse import urlparse
  import mimetypes
  path=urlparse(r.request.url).path
  if path.startswith('/api/'):return mock(r)
  f=root/(path.lstrip('/') or 'index.html')
  if f.is_file():r.fulfill(status=200,body=f.read_bytes(),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
  else:r.fulfill(status=404,body='')
 page.route("**/*",route)
 page.goto('http://127.0.0.1:8765/')
 page.wait_for_timeout(550)
 page.click('#youtubeOpen')
 page.fill('#youtubeQuery','Night Session')
 page.click('#youtubeSearch')
 page.wait_for_selector('.historyChip')
 page.reload()
 page.wait_for_timeout(450)
 page.click('#youtubeOpen')
 assert page.locator('.historyQuery').inner_text()=='Night Session'
 page.click('.historyQuery')
 assert page.input_value('#youtubeQuery')=='Night Session'
 page.click('.historyClear')
 assert page.evaluate("localStorage.getItem('cs.ytRecent')")=='[]'
 page.click('#closeYouTube')
 print('exit transition',page.evaluate("document.querySelector('#youtubeDialog').getAnimations().map(a=>a.transitionProperty)"))
 page.wait_for_timeout(350)
 page.evaluate("""()=>{for(let i=0;i<6;i++)document.querySelector('#libraryToggle').click()}""")
 page.wait_for_timeout(650)
 assert page.locator('.sidebar').is_visible()
 assert page.locator('.sidebar.railMoving').count()==0
 assert not errors,errors
 print('Origin reload, history, clear and rapid sidebar toggles passed')
 browser.close()
srv.shutdown()
